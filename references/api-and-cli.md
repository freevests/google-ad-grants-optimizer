# Google Ads API for grant accounts (Python)

Use the official **`google-ads`** Python library for audits and bulk changes. The UI is fine for
one-off edits, but the API is dramatically faster for auditing and for fixing many ads/keywords at
once. This file covers credentials, the pitfalls that block most first-time setups, and the
read-only audit queries.

## Install
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install "google-ads>=28,<29"   # pin the major version; each maps to a Google Ads API version
```
Pin the major version — Google sunsets old API versions ~quarterly, and an unpinned upgrade can
break field names/GAQL. `google-ads` 28.x targets API v21.

## Credentials — you need FOUR things
| Value | Where it comes from |
|---|---|
| `developer_token` | Google Ads **Manager (MCC)** account → Tools → API Center |
| `client_id` + `client_secret` | Google Cloud project → enable Google Ads API → OAuth client ID, type **Desktop app** |
| `refresh_token` | Generated once via the OAuth Desktop loopback flow (below) |
| `login_customer_id` | The **MCC** account ID, **digits only** (no dashes) |

Store them in `google-ads.yaml` (gitignore it; never commit/log secrets):
```yaml
developer_token: "..."
client_id: "....apps.googleusercontent.com"
client_secret: "..."
refresh_token: "..."
login_customer_id: "1234567890"   # MCC, digits only
use_proto_plus: true
```
The per-account child id (the grant account itself) is passed per call as `customer_id` — it's
**not** the same as `login_customer_id`.

### Generating the refresh token (Desktop OAuth loopback)
```python
from google_auth_oauthlib.flow import InstalledAppFlow
flow = InstalledAppFlow.from_client_config(
    {"installed": {"client_id": CID, "client_secret": CSECRET,
                   "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                   "token_uri": "https://oauth2.googleapis.com/token",
                   "redirect_uris": ["http://localhost"]}},
    scopes=["https://www.googleapis.com/auth/adwords"])
creds = flow.run_local_server(port=0, prompt="consent")
print(creds.refresh_token)
```
Run on the user's machine (it opens their browser). If the OAuth consent screen is in **Testing**,
refresh tokens expire after 7 days — **Publish to Production** for a durable token.

## The pitfalls that block setup (check these first)
- **Developer token access level.** A new token is **"Test access"** and can only query *test*
  accounts — it returns `DEVELOPER_TOKEN_NOT_APPROVED` against a real account. You must apply for
  **Basic access** in the MCC API Center. This is the #1 first-call blocker.
- **`login_customer_id`** is required when operating through an MCC, and must be **digits only**.
  Mixing it up with the child `customer_id` causes `USER_PERMISSION_DENIED`.
- **Money is in micros**: $1.00 = 1,000,000 micros. `$2 → 2_000_000`, `$329 → 329_000_000`.
- **Update operations need a field mask.** Use
  `client.copy_from(op.update_mask, protobuf_helpers.field_mask(None, op.update._pb))`.
- **First call** should be read-only — `CustomerService.list_accessible_customers()` or a `customer`
  query. If it returns the real account, auth + token level + login_customer_id are all correct.

## Building the client
```python
from google.ads.googleads.client import GoogleAdsClient
client = GoogleAdsClient.load_from_storage("google-ads.yaml", version="v21")
ga = client.get_service("GoogleAdsService")
for batch in ga.search_stream(customer_id="9999999999", query=QUERY):
    for row in batch.results:
        ...
```

## Read-only audit queries (copy/paste)
- **Account CTR (compliance):**
  `SELECT metrics.clicks, metrics.impressions, metrics.ctr FROM customer WHERE segments.date DURING THIS_MONTH`
- **Campaigns:** `SELECT campaign.name, campaign.status, campaign.advertising_channel_type,
  campaign.bidding_strategy_type, campaign_budget.amount_micros, metrics.impressions, metrics.clicks,
  metrics.ctr, metrics.conversions FROM campaign WHERE segments.date DURING LAST_30_DAYS`
- **Conversion actions:** `SELECT conversion_action.name, conversion_action.status,
  conversion_action.primary_for_goal, conversion_action.category, conversion_action.origin
  FROM conversion_action`
- **Ad final URLs (404 audit):** `SELECT campaign.name, ad_group_ad.ad.id, ad_group_ad.ad.final_urls
  FROM ad_group_ad WHERE campaign.status = 'ENABLED'`
- **Keywords + QS:** `SELECT ad_group.name, ad_group_criterion.keyword.text,
  ad_group_criterion.keyword.match_type, ad_group_criterion.status,
  ad_group_criterion.quality_info.quality_score FROM keyword_view WHERE segments.date DURING LAST_30_DAYS`
- **Search terms (negatives):** `SELECT search_term_view.search_term, metrics.clicks,
  metrics.conversions, metrics.cost_micros FROM search_term_view WHERE segments.date DURING LAST_30_DAYS
  ORDER BY metrics.cost_micros DESC`

## Common write operations (mutate live account — confirm first)
- **Fix a 404 landing URL:** `AdService.mutate_ads`, update `ad.final_urls` (+ field mask). Doesn't
  reset ad learning.
- **Pause / remove a keyword:** `AdGroupCriterionService.mutate_ad_group_criteria` (update status, or
  `op.remove = resource_name`). Create + remove can be combined to "replace" a keyword.
- **Add negative keywords:** `CampaignCriterionService.mutate_campaign_criteria` with `negative = True`.
- **Validate before writing:** set `validate_only = True` on the mutate request to have Google check
  the payload without persisting.

A bundled, self-contained auditor is at `../scripts/account_audit.py` — point it at `google-ads.yaml`
and the customer id to print the full read-only scorecard.
