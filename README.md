# Google Ad Grants Optimizer — a Claude skill

A [Claude](https://claude.com/claude-code) skill that encodes a senior paid-search
strategist's playbook for **maximizing the Google Ad Grants program** — the
**$10,000/month** in free Google Search advertising for nonprofits, charities, churches,
and NGOs.

It was built from a real, end-to-end engagement optimizing a live grant account, so it
captures the problems that actually sink grant accounts — not just the textbook rules.

## What it does

- **Sets honest expectations** — Ad Grants is Search-only (not SEO/YouTube/Maps), the $2
  CPC cap, why "rank #1 everywhere" isn't the goal.
- **Audits an existing account in priority order** — the diagnostics that matter most:
  - **Conversion tracking traps** — e.g. a vanity *pageview* set as the primary conversion,
    which makes Maximize Conversions optimize toward nothing useful so the account barely
    serves; or meaningful GA4 events stuck "Hidden" and unused.
  - **Broken (404) ad landing pages** — "pretty" URLs that don't exist on the real site,
    silently wasting budget and triggering disapprovals.
  - Keyword policy, the 5% CTR rule, structure, bidding, geo.
- **Fixes conversions first** — GA4 key events → import to Google Ads → set **Primary**,
  demote vanity actions (and which steps are UI-only vs. API).
- **Builds compliant campaigns** — intent-themed structure, keyword strategy, RSA copy.
- **Tooling** — the official `google-ads` Python library, with the credential pitfalls that
  block first-time setup (developer-token Basic access, `login_customer_id`, micros).

## What's inside

```
SKILL.md                          The playbook (workflow, rules, pitfalls)
references/
  compliance-rules.md             Full Ad Grants policy + a compliance scorecard
  account-audit.md                Prioritized diagnostic checklist + GAQL queries
  conversion-tracking.md          GA4 → Ads setup and the vanity-conversion fix
  api-and-cli.md                  Google Ads API setup, pitfalls, read-only audit queries
  campaign-architecture.md        Keyword strategy, structure, and ad copy for nonprofits
scripts/
  account_audit.py                Self-contained, read-only account auditor
  keyword_policy.py               Validate keywords against Ad Grants policy (no API needed)
google-ad-grants-optimizer.skill  Packaged skill for one-step install
```

## Install

**Claude Code / CLI:** copy the skill folder into your skills directory —

```bash
git clone https://github.com/freevests/google-ad-grants-optimizer.git
cp -R google-ad-grants-optimizer ~/.claude/skills/google-ad-grants-optimizer
# (remove the repo-only files if you like: README.md, .skill, evals/)
```

Or install the packaged **`google-ad-grants-optimizer.skill`** file via your Claude skills
installer.

## Try the bundled tools without Claude

```bash
pip install "google-ads>=28,<29"

# Validate keywords against Ad Grants policy (no API needed):
python scripts/keyword_policy.py --brand "acme,foundation" "church in sacramento" "free" "donate now"

# Read-only audit of a live grant account (needs a google-ads.yaml — see references/api-and-cli.md):
python scripts/account_audit.py --config google-ads.yaml --customer-id 1234567890
```

## License

Provided as-is for nonprofit use. Adapt freely for your organization.
