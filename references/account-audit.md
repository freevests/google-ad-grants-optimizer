# Ad Grants account audit — prioritized diagnostic

Most grant accounts already exist and are broken in predictable ways. Run this audit **in
order** — the top items are both the most common and the most damaging. For each, the symptom,
how to check, and the fix.

You can run the read-only checks via the Google Ads UI, or much faster with the bundled
`scripts/account_audit.py` (see `api-and-cli.md` for setup). Below, GAQL = Google Ads Query
Language, used by `GoogleAdsService.search`.

## 1. Conversion tracking sanity ⭐ (the usual root cause)

**Why first:** Maximize Conversions bids toward the *primary* conversions. If those are wrong,
missing, or vanity, the account optimizes toward nothing useful and barely serves — the classic
"ads aren't spending / no impressions" complaint.

Check the conversion actions:
```sql
SELECT conversion_action.name, conversion_action.status,
       conversion_action.primary_for_goal, conversion_action.category,
       conversion_action.origin, conversion_action.type
FROM conversion_action
```
Red flags:
- A **pageview / engagement event set as primary** (category PAGE_VIEW or DEFAULT, e.g. an
  "About Us" page view, `session_start`, `user_engagement`, `scroll`). → Vanity. Demote to
  Secondary or remove.
- Meaningful GA4 events sitting **`status = HIDDEN`** (imported but never activated) — they do
  nothing until enabled and set primary.
- **No enabled, primary conversion at all** → smart bidding is flying blind.

Also confirm conversions are actually recording:
```sql
SELECT metrics.conversions FROM customer WHERE segments.date DURING LAST_30_DAYS
```
0 conversions over 30 days with active campaigns is a strong signal something's broken upstream
(no valid action, or the action doesn't fire on the site). Fix per `conversion-tracking.md`.

## 2. Landing-page health ⭐ (silent budget killer)

**Why:** Whoever set up the account often used clean/"pretty" URLs that don't exist on the real
site. A static site may serve `/contact.html`, but the ad points at `/contact-us` → **404**.
Google disapproves ads with broken destinations and every click is wasted.

Pull every ad's final URL:
```sql
SELECT campaign.name, ad_group.name, ad_group_ad.ad.id, ad_group_ad.ad.final_urls
FROM ad_group_ad WHERE campaign.status = 'ENABLED'
```
Then **HTTP-check each unique URL** (curl `-o /dev/null -w "%{http_code}"`). Anything not 200 →
repoint to the correct live page. Also check **sitelink/asset** final URLs the same way. Ad
final URLs are editable in place via the API (`AdService.mutate_ads`, update `final_urls`) without
resetting ad learning — ideal for fixing many at once.

## 3. Keyword policy

```sql
SELECT ad_group.name, ad_group_criterion.keyword.text,
       ad_group_criterion.keyword.match_type, ad_group_criterion.status,
       ad_group_criterion.quality_info.quality_score
FROM keyword_view WHERE segments.date DURING LAST_30_DAYS
```
Flag: single-word keywords (validate with `scripts/keyword_policy.py`), overly generic terms,
and QS < 3. Fix by replacing single words with multi-word intent/brand phrases, pausing/reworking
low-QS terms, and adding negatives for irrelevant traffic.

## 4. CTR health (the 5% rule)
```sql
SELECT metrics.clicks, metrics.impressions, metrics.ctr
FROM customer WHERE segments.date DURING THIS_MONTH
```
Repeat for `LAST_MONTH`. Below 5% this month = warning; below 5% two months running = deactivation
risk. Mine the search-terms report for waste:
```sql
SELECT search_term_view.search_term, metrics.clicks, metrics.impressions,
       metrics.ctr, metrics.cost_micros, metrics.conversions
FROM search_term_view WHERE segments.date DURING LAST_30_DAYS
ORDER BY metrics.cost_micros DESC
```
Add high-click / zero-conversion or irrelevant terms as negatives.

## 5. Structure & bidding
```sql
SELECT campaign.name, campaign.status, campaign.advertising_channel_type,
       campaign.bidding_strategy_type, campaign_budget.amount_micros
FROM campaign WHERE segments.date DURING LAST_30_DAYS
```
Confirm: SEARCH channel, a smart bidding strategy (MAXIMIZE_CONVERSIONS etc.), ≥2 ad groups per
campaign, ≥2 ads per ad group, ≥2 sitelinks, and Search-only network settings. Confirm geo-targeting
exists (`campaign_criterion` location criteria).

## Audit output
Summarize findings as a prioritized scorecard (see the scorecard in `compliance-rules.md`), leading
with the conversion + landing-page issues since they gate everything else. For each finding give the
concrete fix and whether it's UI-only (GA4 link/import) or doable via the API.
