# Google Ad Grants — full compliance rules

Ad Grants accounts must follow program policies *in addition* to normal Google Ads policies.
Violations cause throttling, ad disapproval, or account deactivation. These are the rules that
actually get accounts in trouble, with how each is enforced and how to stay clean.

## 1. 5% click-through rate (CTR)
- The account must maintain **at least 5% CTR every calendar month**, measured account-wide.
- **Two consecutive months below 5% → the account is temporarily deactivated** (recoverable,
  but you have to request reactivation and fix the cause).
- Implication: a few irrelevant, high-impression/low-click keywords can sink the whole account.
  Favor tightly-themed, high-intent keywords; mine the search-terms report for negatives; pause
  keywords that get impressions but no clicks.

## 2. Bidding & the $2.00 CPC cap
- Manual CPC bids are capped at **$2.00**.
- The cap is **waived** when the campaign uses an eligible automated/smart bidding strategy:
  **Maximize Conversions**, **Maximize Conversion Value**, **Target CPA**, or **Target ROAS**.
- Smart bidding requires **conversion data** to work. With zero valid conversions it has nothing
  to optimize toward and the account may barely serve — which is why fixing conversions is the
  precondition for everything else.

## 3. Keyword quality
- **No single-word keywords**, except a short list of allowed exceptions (your own brand terms,
  certain medical/recognized terms). A one-word brand keyword should be replaced with the full
  multi-word name (e.g. `acme` → `the acme foundation`).
- **No overly generic keywords** (e.g. bare `donate`, `free`, `book`, `youtube`). Add specific,
  intent- or location-qualified terms.
- **Quality score must be ≥ 3.** Keywords with QS 1–2 should be paused or reworked (improve ad
  relevance, landing page, or drop the term). Note: a keyword with too little data may show no
  QS yet — that's not itself a violation.

## 4. Account structure minimums
- Each **campaign** must have **≥ 2 ad groups**.
- Each **ad group** must have **≥ 2 active ads** (responsive search ads).
- The account must have **≥ 2 sitelink** extensions.
- These are checked by the program; missing them limits or flags the account.

## 5. Conversion tracking
- Valid conversion tracking is **required**, with at least **1 conversion per month**.
- Conversions must be **meaningful** — a real action (form submit, donation/registration click,
  "watch live" click, RSVP, call). Pageviews and auto-collected engagement events (page_view,
  scroll, session_start, user_engagement) are **not** meaningful and must not be your primary
  conversion. See `conversion-tracking.md`.

## 6. Geo-targeting
- Campaigns must target a defined geography (where the org operates/serves), not "all countries".

## 7. Network & campaign type
- **Search Network only.** No Display, Video/YouTube, Discovery, Shopping, or Search-partner
  networks. Keep `target_content_network` and `target_partner_search_network` off.

## 8. Account activity & other program terms
- Keep the account active (regular logins / management). Maintain a valid nonprofit status with
  Google for Nonprofits. Don't run ads for non-mission commercial purposes, and follow the
  program's content rules (the org must own the domain it advertises, ads link to that domain, etc.).

## Quick compliance scorecard (what to verify)
1. Account CTR this month ≥ 5%? Last month ≥ 5%? (two-month risk)
2. At least one **enabled, primary, meaningful** conversion action? Conversions > 0 in last 30 days?
3. Any single-word or generic keywords? Any QS < 3?
4. Every campaign ≥ 2 ad groups, every ad group ≥ 2 ads, account ≥ 2 sitelinks?
5. All campaigns Search-only with smart bidding (Maximize Conversions)?
6. Geo-targeting set to the real service area?
7. Every ad's final URL returns HTTP 200 (no 404 landing pages)?
