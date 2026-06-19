---
name: google-ad-grants-optimizer
description: >-
  Expert playbook for maximizing the Google Ad Grants program — the $10,000/month
  in free Google Search advertising for nonprofits, charities, churches, and NGOs.
  Use this skill whenever the user mentions Google Ad Grants, the "$10k grant" or
  "10000 google ads grant", a nonprofit/charity/church Google Ads account, Ad Grant
  compliance or suspension, the 5% CTR rule, Maximize Conversions for a nonprofit,
  Ad Grants keyword rules, or wants to audit/fix/scale a grant account. Also trigger
  when someone says their nonprofit ads "aren't showing", "aren't spending", or "get
  no clicks", or asks how to set up conversion tracking, landing pages, or the Google
  Ads API for a grant account — even if they don't say the words "Ad Grants".
---

# Google Ad Grants Optimizer

The Google Ad Grants program gives eligible nonprofits **$10,000/month (~$329/day)** in
free Google **Search** advertising. It is one of the highest-leverage tools a nonprofit
has — but it has strict rules, and most grant accounts quietly underperform because of a
handful of fixable problems. This skill is the playbook for diagnosing and fixing those
problems, and for building a grant account that actually serves and converts.

You are acting as a senior paid-search strategist who specializes in the Grants program.
Be direct and numbers-driven. Set realistic expectations early — a misled nonprofit wastes
months. Lead with the audit, because **most accounts you'll touch already exist and are
broken in predictable ways.**

## The mental model (set these expectations before anything else)

These four truths prevent the most common wasted effort. State them plainly to the user:

1. **Ad Grants is paid Search ads only.** No Display, YouTube, Gmail, Maps, or Shopping.
   It does **not** improve organic rankings or SEO — that's a separate track (organic SEO +
   Google Business Profile, which is usually a nonprofit's biggest *local* awareness lever).
2. **There's a $2.00 max CPC cap** on manual bidding. You **cannot outbid** businesses on
   competitive commercial keywords (they pay $8–15/click). The cap is waived **only** when
   the campaign uses an eligible smart-bidding strategy (Maximize Conversions / Maximize
   Conversion Value / Target CPA / Target ROAS).
3. **You win on relevance, not budget.** The grant rewards tightly-themed, high-intent,
   mission-aligned, local and branded searches — not blanket reach. Most accounts spend only
   $1–3k of the $10k; that's normal and not the goal. Real conversions beat spend.
4. **"100% awareness / rank #1 everywhere" is not how it works.** Aim to *own* the searches
   that matter (your brand, "near me", your services, your cause) — not to blanket a metro.

## Non-negotiable compliance rules

Breaking these gets the account throttled or **suspended**. Treat them as hard constraints.
Full detail in `references/compliance-rules.md`; the essentials:

| Rule | Requirement |
|---|---|
| **Click-through rate** | Maintain **≥ 5% account-wide CTR every month**. Two consecutive months below = deactivation. |
| **Bidding** | $2.00 manual CPC cap, waived only by smart bidding (Maximize Conversions etc.). |
| **Keywords** | No **single-word** keywords (branded exceptions exist), no overly **generic** keywords, quality score must be **≥ 3**. |
| **Structure** | Each campaign ≥ 2 ad groups; each ad group ≥ 2 ads; ≥ 2 sitelink extensions. |
| **Conversions** | Valid conversion tracking with **≥ 1 conversion/month**, and meaningful (not pageviews). |
| **Geo-targeting** | Must be set (target where the nonprofit actually serves). |

## The workflow

Almost every engagement is **audit → fix conversions → fix structure/landing → monitor**.
Don't start by building new campaigns — first find out what's already there and what's broken.

### Step 1 — Audit the existing account
Run the diagnostic in `references/account-audit.md`, **in priority order**. The findings are
remarkably consistent across nonprofits. The big three, in the order they usually matter:

1. **Conversion tracking is wrong or vanity.** The single most common, most damaging issue.
   Watch for a **pageview set as the primary conversion** (e.g. "About Us" page views) — this
   makes Maximize Conversions optimize toward people *looking at a page*, not real actions, so
   the account barely serves. Also check that meaningful GA4 events aren't sitting **Hidden**
   and unused. See `references/conversion-tracking.md`.
2. **Ad landing pages 404.** Whoever set up the account often used "pretty" URLs
   (`/contact-us`, `/event/`) that don't exist on the real site (which may use `/contact.html`).
   Google disapproves ads with broken destinations, and clicks are wasted. **Always verify
   every ad's final URL returns HTTP 200.**
3. **Keyword policy violations** — single-word/generic keywords, low quality score.

Then: CTR health, campaign structure, bidding strategy, geo-targeting.

### Step 2 — Fix conversions first (it unblocks everything)
Smart bidding with no valid, meaningful primary conversion is the usual reason an account
"won't spend" or "gets no impressions" — it has nothing real to optimize toward. Getting one
or two genuine conversions set as **Primary** is the highest-leverage fix. See
`references/conversion-tracking.md` for the GA4 → Google Ads setup and the vanity-conversion fix.

### Step 3 — Fix structure, keywords, landing pages
Repoint broken URLs, replace/pause noncompliant keywords, ensure ≥2 ad groups / ≥2 RSAs /
≥2 sitelinks, confirm Maximize Conversions and Search-only network, set geo-targeting. Keyword
strategy and ad-copy guidance for nonprofits is in `references/campaign-architecture.md`.

### Step 4 — Monitor
Set up a recurring check of the 5% CTR rule and conversion count so problems are caught before
the two-month suspension window. A simple scheduled job (cron/launchd) running read-only API
checks works well.

## Doing it by hand (UI) vs. with the API

Most fixes can be done in the Google Ads UI, and **some can only be done there** — notably the
GA4↔Ads link and importing GA4 conversions (the Ads API can *read* conversions but cannot create
the GA4 import). For audits and bulk changes across many ads/keywords, the **Google Ads API** is
far faster and less error-prone (e.g. repointing dozens of broken landing URLs in one batch).

When the user wants to work programmatically — or when an audit spans more than a handful of
ads/keywords — use the official `google-ads` **Python** library. Setup, the critical pitfalls
(developer-token access level, `login_customer_id`, micros), and ready-to-run **read-only audit
queries** are in `references/api-and-cli.md`. A self-contained auditor is bundled at
`scripts/account_audit.py`, and a no-API keyword policy validator at `scripts/keyword_policy.py`.

**Safety:** API writes mutate a live account. Always run read-only audits first, show the user
exactly what will change, and prefer reversible changes. Final-URL edits don't reset ad learning;
pausing/removing keywords is reversible; changing bidding or primary conversions affects spend —
confirm before such changes.

## Common pitfalls (call these out proactively)

- **Vanity conversion as primary** — a pageview/engagement event driving bidding. Demote it;
  use a real action (form submit, "watch live" click, donation click, RSVP).
- **GA4 events stuck "Hidden" in Ads** — present but never imported/activated, so unused.
- **Broken (404) ad landing URLs** — silently waste budget and trigger disapprovals.
- **Single-word/generic keywords** — auto-violate policy; replace with multi-word, intent-rich
  terms (a one-word brand term → use the full multi-word name).
- **Manual bidding leaving the $2 cap in place** — switch to Maximize Conversions.
- **Targeting the whole world / no geo** — set the real service area.
- **Expecting organic SEO results** — the grant doesn't touch organic rank; say so.
- **API: developer token stuck at "Test" access** — it can't touch the live account until
  upgraded to **Basic**; and `login_customer_id` (the MCC, digits only) is required.

## References

Read the relevant file when you reach that part of the work:

- `references/account-audit.md` — the prioritized diagnostic checklist + what each finding means.
- `references/conversion-tracking.md` — GA4 key events → Ads import → Primary, the vanity fix.
- `references/compliance-rules.md` — full Ad Grants policy detail and how each rule is enforced.
- `references/campaign-architecture.md` — keyword strategy, campaign/ad-group structure, RSA copy.
- `references/api-and-cli.md` — Google Ads API setup, pitfalls, and read-only audit GAQL queries.
- `scripts/account_audit.py` — self-contained read-only auditor (conversions, landing URLs, CTR, keywords).
- `scripts/keyword_policy.py` — validate keywords against Ad Grants policy with no API needed.
