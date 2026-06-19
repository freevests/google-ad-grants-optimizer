#!/usr/bin/env python3
"""Read-only Google Ad Grants account auditor.

Runs the prioritized diagnostic from references/account-audit.md against a live account and
prints a compliance scorecard. READ-ONLY: it never mutates the account.

Setup (see references/api-and-cli.md):
    pip install "google-ads>=28,<29"
    # create google-ads.yaml with developer_token, client_id, client_secret,
    # refresh_token, login_customer_id (MCC, digits only), use_proto_plus: true

Usage:
    python account_audit.py --config google-ads.yaml --customer-id 9999999999
    python account_audit.py --config google-ads.yaml --customer-id 9999999999 --skip-url-check

The developer token must be at Basic access (not Test) or calls fail. login_customer_id is the
MCC; --customer-id is the grant account itself.
"""
import argparse
import sys
import urllib.request

API_VERSION = "v21"
MIN_CTR = 0.05
MIN_QS = 3
VANITY_CATEGORIES = {"PAGE_VIEW", "DEFAULT"}
VANITY_NAME_HINTS = ("page_view", "session_start", "user_engagement", "scroll", "first_visit",
                     "about", "view")

try:
    from google.ads.googleads.client import GoogleAdsClient
except ImportError:
    print("Install the client first:  pip install 'google-ads>=28,<29'", file=sys.stderr)
    sys.exit(2)

# Reuse the pure-logic keyword validator that ships beside this script.
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from keyword_policy import validate_keyword  # noqa: E402


def rows(ga, cid, query):
    for batch in ga.search_stream(customer_id=cid, query=query):
        for r in batch.results:
            yield r


def http_status(url, timeout=10):
    try:
        req = urllib.request.Request(url, method="GET", headers={"User-Agent": "ad-grants-audit"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return None


def main() -> int:
    ap = argparse.ArgumentParser(description="Read-only Ad Grants account audit.")
    ap.add_argument("--config", default="google-ads.yaml", help="Path to google-ads.yaml")
    ap.add_argument("--customer-id", required=True, help="Grant account customer id (digits only)")
    ap.add_argument("--brand", default="", help="Comma-separated brand terms exempt from single-word rule")
    ap.add_argument("--skip-url-check", action="store_true", help="Skip HTTP checks on landing URLs")
    args = ap.parse_args()

    cid = "".join(ch for ch in args.customer_id if ch.isdigit())
    client = GoogleAdsClient.load_from_storage(args.config, version=API_VERSION)
    ga = client.get_service("GoogleAdsService")
    brands = [b for b in args.brand.split(",") if b.strip()]
    issues = []

    print(f"\n=== Ad Grants audit: customer {cid} ===\n")

    # 1) Conversion tracking
    print("1. CONVERSION TRACKING")
    primary_meaningful = 0
    for r in rows(ga, cid, """SELECT conversion_action.name, conversion_action.status,
            conversion_action.primary_for_goal, conversion_action.category
            FROM conversion_action"""):
        ca = r.conversion_action
        name, status = ca.name, ca.status.name
        cat, primary = ca.category.name, ca.primary_for_goal
        vanity = cat in VANITY_CATEGORIES or any(h in name.lower() for h in VANITY_NAME_HINTS)
        tag = ""
        if status == "ENABLED" and primary and vanity:
            tag = "  <-- VANITY set PRIMARY: demote/remove"; issues.append(f"Vanity primary conversion: {name}")
        elif status == "ENABLED" and primary:
            tag = "  <-- primary (good)"; primary_meaningful += 1
        elif status == "HIDDEN" and not vanity:
            tag = "  <-- meaningful but HIDDEN: import + set primary"
        print(f"   - {name[:42]:42} status={status:8} primary={primary} cat={cat}{tag}")
    if primary_meaningful == 0:
        issues.append("No meaningful ENABLED+primary conversion — smart bidding has no real target")
        print("   ! No meaningful primary conversion — bidding is flying blind.")

    conv30 = 0.0
    for r in rows(ga, cid, "SELECT metrics.conversions FROM customer WHERE segments.date DURING LAST_30_DAYS"):
        conv30 = r.metrics.conversions
    print(f"   conversions (last 30d): {conv30:g}" + ("  ! expected >=1/month" if conv30 < 1 else ""))
    if conv30 < 1:
        issues.append("0 conversions in last 30 days")

    # 2) Landing-page health
    print("\n2. LANDING PAGES (ad final URLs)")
    urls = {}
    for r in rows(ga, cid, """SELECT campaign.name, ad_group_ad.ad.final_urls
            FROM ad_group_ad WHERE campaign.status='ENABLED'"""):
        for u in r.ad_group_ad.ad.final_urls:
            urls.setdefault(u, set()).add(r.campaign.name)
    if args.skip_url_check:
        print(f"   {len(urls)} unique URL(s) (HTTP check skipped)")
    else:
        for u in sorted(urls):
            code = http_status(u)
            ok = code == 200
            if not ok:
                issues.append(f"Broken landing URL ({code}): {u}")
            print(f"   [{ 'OK ' if ok else 'BAD' }] {code}  {u}")

    # 3) CTR (5% rule)
    print("\n3. CTR (>= 5%)")
    def ctr_for(period):
        for r in rows(ga, cid, f"SELECT metrics.clicks, metrics.impressions, metrics.ctr FROM customer WHERE segments.date DURING {period}"):
            return r.metrics.ctr, r.metrics.impressions
        return 0.0, 0
    this_ctr, this_impr = ctr_for("THIS_MONTH")
    last_ctr, _ = ctr_for("LAST_MONTH")
    print(f"   this month: {this_ctr:.2%}   last month: {last_ctr:.2%}")
    if this_ctr < MIN_CTR and this_impr > 0:
        issues.append(f"CTR this month {this_ctr:.2%} below 5%")
        if last_ctr < MIN_CTR:
            issues.append("CTR below 5% two months running — DEACTIVATION RISK")

    # 4) Keyword policy
    print("\n4. KEYWORDS (policy + quality score)")
    bad_kw = 0
    for r in rows(ga, cid, """SELECT ad_group_criterion.keyword.text,
            ad_group_criterion.status, ad_group_criterion.quality_info.quality_score
            FROM keyword_view WHERE segments.date DURING LAST_30_DAYS"""):
        c = r.ad_group_criterion
        if c.status.name != "ENABLED":
            continue
        err = validate_keyword(c.keyword.text, brands)
        qs = c.quality_info.quality_score
        if err:
            bad_kw += 1; print(f"   ✗ {c.keyword.text!r}: {err}")
        elif qs and qs < MIN_QS:
            bad_kw += 1; print(f"   ✗ {c.keyword.text!r}: quality score {qs} < {MIN_QS}")
    if bad_kw:
        issues.append(f"{bad_kw} keyword policy/QS issue(s)")
    else:
        print("   no policy/quality-score issues found")

    # 5) Structure & bidding
    print("\n5. CAMPAIGNS (channel / bidding)")
    for r in rows(ga, cid, """SELECT campaign.name, campaign.status,
            campaign.advertising_channel_type, campaign.bidding_strategy_type
            FROM campaign WHERE campaign.status='ENABLED'"""):
        ch = r.campaign.advertising_channel_type.name
        bid = r.campaign.bidding_strategy_type.name
        warn = "" if ch == "SEARCH" else "  ! not SEARCH"
        if "MAXIMIZE" not in bid and "TARGET" not in bid:
            warn += "  ! not smart bidding (keeps $2 cap)"
        print(f"   - {r.campaign.name[:40]:40} {ch}/{bid}{warn}")

    # Scorecard
    print("\n=== SCORECARD ===")
    if not issues:
        print("✓ No blocking issues found.")
    else:
        for i in issues:
            print(f"  ✗ {i}")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
