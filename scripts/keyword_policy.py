#!/usr/bin/env python3
"""Validate keywords against Google Ad Grants policy — no API or credentials needed.

Ad Grants disallows single-word keywords (with limited branded/recognized exceptions) and
overly generic keywords. This is pure logic so it can run anywhere and be unit-tested.

Usage:
    python keyword_policy.py "church in sacramento" "free" "rccg"
    python keyword_policy.py --brand acme,foundation < keywords.txt
    echo "donate now" | python keyword_policy.py

Exit code is non-zero if any keyword violates policy (handy in scripts/CI).
"""
import argparse
import sys

# Single words commonly exempt: extend with the org's brand terms via --brand.
DEFAULT_BRAND_EXCEPTIONS = set()

# Tokens that are too generic to stand on their own for Ad Grants.
GENERIC = {
    "free", "donate", "donation", "donations", "give", "video", "videos", "news",
    "today", "youtube", "church", "charity", "nonprofit", "help", "god", "jesus",
    "bible", "prayer", "love", "hope", "music", "kids", "near", "info", "online",
}


def is_single_word(text: str) -> bool:
    return len(text.strip().split()) <= 1


def validate_keyword(text: str, brand_exceptions=None) -> str | None:
    """Return an error string if the keyword violates Ad Grants policy, else None."""
    t = text.strip().lower()
    if not t:
        return "empty keyword"
    brands = {b.strip().lower() for b in (brand_exceptions or DEFAULT_BRAND_EXCEPTIONS)}
    if is_single_word(t):
        if t in brands:
            return None
        return ("single-word keyword (not allowed by Ad Grants unless it is a recognized "
                "brand term) — use a multi-word phrase")
    tokens = [w for w in t.split() if w not in brands]
    if tokens and all(w in GENERIC for w in tokens):
        return "overly generic for Ad Grants — add specific or location terms"
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate keywords against Ad Grants policy.")
    ap.add_argument("keywords", nargs="*", help="Keywords to check (or pipe one per line via stdin).")
    ap.add_argument("--brand", default="", help="Comma-separated brand terms exempt from the single-word rule.")
    args = ap.parse_args()

    keywords = list(args.keywords)
    if not sys.stdin.isatty():
        keywords += [ln.strip() for ln in sys.stdin if ln.strip()]
    if not keywords:
        ap.error("provide keywords as arguments or via stdin")

    brands = [b for b in args.brand.split(",") if b.strip()]
    bad = 0
    for kw in keywords:
        err = validate_keyword(kw, brands)
        if err:
            bad += 1
            print(f"  ✗ {kw!r}: {err}")
        else:
            print(f"  ✓ {kw!r}")
    print(f"\n{len(keywords) - bad}/{len(keywords)} compliant; {bad} violation(s).")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
