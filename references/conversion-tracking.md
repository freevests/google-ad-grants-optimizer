# Conversion tracking for Ad Grants (GA4 → Google Ads)

Getting conversions right is the highest-leverage work in a grant account. Maximize Conversions
bidding only performs when it optimizes toward **real, meaningful, primary** conversions. This
file covers the setup, the most common trap, and exactly which steps are UI-only vs. API.

## What counts as a meaningful conversion
A real action that reflects the nonprofit's goal, e.g.:
- **Plan a visit / RSVP / register** — a form submit (ideally landing on a distinct thank-you URL)
- **Donate / give** — a click to the donation platform (often an outbound link)
- **Watch live / watch service** — a click to the stream or a video play event
- **Contact / prayer / volunteer request** — a form submit
- **Call** — a phone-call click

**Not** meaningful (never set these as primary): `page_view`, `session_start`, `scroll`,
`user_engagement`, `first_visit`, generic "About Us" pageviews. These auto-collect and make
bidding chase eyeballs instead of outcomes.

## The setup, end to end

### A. Make sure the site actually fires the action (GA4)
- If the site already uses GA4 (gtag/GTM), meaningful interactions may already fire as events
  (e.g. an outbound click to YouTube/donation, or a form-submit handler calling
  `gtag('event','plan_visit',...)`). Confirm in **GA4 → Realtime** by performing the action.
- If there's **no distinct action** (e.g. "Visit" is just a homepage anchor, no form), you may
  need a light site change: add a real form with a **thank-you page** (a distinct URL = a clean
  conversion), or fire a custom `gtag` event on the button/submit. A thank-you-page pageview or a
  dedicated event is what you'll mark as a key event.
- For outbound actions (donation link, "watch live" → YouTube), GA4 **Enhanced Measurement**
  already captures outbound clicks automatically — no new code needed.

### B. Mark them as **Key events** in GA4  *(UI-only)*
- **GA4 → Admin → Key events → New key event** → type the exact event name (e.g. `plan_visit`,
  `watch_live`). Typing the name works even before GA4 has seen the event.
- Spelling must match what the site fires, exactly (lowercase, underscores).
- Note: do **not** confuse "Create event" (which builds a *new* derived event from existing ones)
  with "Key events" (which marks an event as a conversion). For events the site already fires you
  only need **Key events**.

### C. Import into Google Ads & set Primary  *(UI-only — the API cannot create this)*
- **Google Ads → Goals → Conversions → New conversion action → Import → Google Analytics 4
  properties → Web** → select the key events → **Import**.
- Newly-marked GA4 key events can take a few hours to appear in the Ads import list.
- After import they may arrive **Hidden** or as "Secondary/Other". Open each → **set Primary**
  (use for bidding optimization). Maximize Conversions optimizes toward primary actions.
- **Demote the vanity action**: set any pageview/engagement conversion to **Secondary**, or remove
  it, so bidding stops chasing it.

### D. What the API can and cannot do here
- **Cannot:** create the GA4↔Ads link, or import GA4 events as conversions. These are UI/account
  operations.
- **Can:** *read* conversion actions and metrics to verify the setup (status, primary_for_goal,
  origin, category — see `account-audit.md`), and confirm conversions > 0. Use the API to **audit
  and verify**, the UI to **configure**.

## Verifying it worked
After configuring, re-read the conversion actions (GAQL in `account-audit.md`). You want your real
actions showing **status = ENABLED** and **primary_for_goal = true**, and the vanity action
REMOVED or not primary. Then watch GA4 Realtime / the Ads conversions column over the next few days
as traffic flows — conversions count rising from 0 confirms the loop is closed.

## Why this unblocks the account
A grant account with Maximize Conversions but no valid primary conversion (or only a vanity one)
typically shows ~0 impressions and "won't spend". Once a meaningful primary conversion exists *and*
landing pages work (see audit step 2), smart bidding has a real target and serving ramps up. This
pairing — real primary conversion + working landing pages — is the core unlock.
