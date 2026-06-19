# Campaign architecture & keyword strategy for nonprofits

How to structure a grant account that stays compliant and converts. Use this when building new
campaigns or restructuring an account after the audit.

## Structuring principle: themes by searcher intent
Group campaigns/ad groups by what the searcher *wants*, so ads and landing pages match tightly
(high relevance → higher CTR → protects the 5% rule → better quality score). Don't dump every
keyword into one ad group.

Common nonprofit themes (adapt to the mission):
1. **Branded** — the org's name, acronym, leaders' names, location + name. Cheap, near-100%
   impression share, protects your name from competitors. Always run this.
2. **Find-us / "near me"** — "[service] near me", "[service] in [city]", category terms. High intent.
3. **Programs / services** — each major program as its own ad group (food pantry, youth, classes,
   counseling, events), pointing at that program's page.
4. **Cause / need-state** — searches expressing the need your mission meets (e.g. "need help with…",
   "where to donate …", "how to volunteer …"). Often very high CTR and deeply mission-aligned.
5. **Events / time-sensitive** — services, drives, holidays; landing on the event page.

## Keyword rules of thumb (and Ad Grants policy)
- **Multi-word, intent-rich, specific.** No single words (policy), no bare generics. Replace a
  one-word brand term with the full multi-word name.
- Prefer **Phrase** and **Exact** match for control and CTR; use **Broad** sparingly and only with
  smart bidding + good negatives — broad match on a grant account easily tanks CTR.
- Localize: add the city/region to non-branded terms to match real local intent and lift relevance.
- Maintain a **negative keyword** list from the search-terms report (jobs, free stuff, unrelated
  meanings, competitor noise) to protect the 5% CTR rule.
- Keep each ad group's keywords tightly themed to its ads and landing page.

## Ads (responsive search ads)
- **≥ 2 RSAs per ad group** (policy). Provide many headlines (8–15) and ≥ 2 descriptions so Google
  can assemble strong combinations.
- Make headlines specific and warm; include the location, the action, and the brand. Reflect the
  ad group's intent (a "watch online" group's ads should talk about watching online).
- Point `final_url` at the **most relevant live page** (and verify it's HTTP 200 — see audit).
- Add **≥ 2 sitelinks** plus callouts (policy + better CTR). Point sitelinks at real pages.

## Bidding & settings
- **Maximize Conversions** (or Maximize Conversion Value / tCPA) — this waives the $2 cap and is
  required for the account to compete. It needs valid primary conversions to work (see
  `conversion-tracking.md`).
- **Search Network only** — turn off Display Network and Search partners.
- **Geo-target** the real service area; set the right language.
- Daily budget: ~$329/day approaches the $10k/month cap, but expect to spend far less — relevance
  and conversions matter more than maxing spend.

## Landing pages
The grant drives Search clicks to *your site*; conversions happen there. Make sure each campaign's
destination page (a) exists and returns 200, (b) matches the ad's promise, and (c) has a clear
action that fires a tracked conversion (form + thank-you page, donation/stream link, RSVP). A great
ad pointing at a weak or 404 page wastes the click.

## What the grant is NOT for
- Not organic SEO / "rank #1 in Google" — that's organic search + Google Business Profile, a separate
  track worth running alongside the grant for local awareness.
- Not for outbidding commercial advertisers on expensive head terms (the $2 reality) — win on
  branded, local, and high-intent mission terms instead.
