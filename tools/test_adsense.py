#!/usr/bin/env python3
"""Guard: AdSense wiring is config-driven, idempotent, and CSP-permitted.

AdSense approval is a one-shot review. A page that ships without the loader, an
ads.txt that never reaches the site, or a CSP that blocks googlesyndication all
look identical to Google: "no ads, no approval". This test pins the three things
that break silently:

1. With a real ca-pub id, every page gets the verification meta, the loader and
   the consent script, and public/ads.txt gets the matching pub- line.
2. Running it twice changes nothing (no duplicated tags).
3. Clearing the id strips everything back out.
4. next.config.mjs permits the AdSense and consent-message origins.

Run: python3 tools/test_adsense.py
"""
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import add_adsense  # noqa: E402

CLIENT = "ca-pub-1234567890123456"
PAGE = "<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"UTF-8\"><title>x</title></head><body><p>hi</p></body></html>"


def make_site(root: Path) -> None:
    d = root / "public" / "site"
    (d / "tools").mkdir(parents=True)
    (d / "index.html").write_text(PAGE, encoding="utf-8")
    (d / "tools" / "calc.html").write_text(PAGE, encoding="utf-8")


def main() -> int:
    fails: list[str] = []

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_site(root)

        stats = add_adsense.apply(root, CLIENT)
        if stats["changed"] != 2:
            fails.append(f"expected 2 pages changed, got {stats['changed']}")

        home = (root / "public" / "site" / "index.html").read_text(encoding="utf-8")
        for needle in (
            f'<meta name="google-adsense-account" content="{CLIENT}">',
            "pagead2.googlesyndication.com/pagead/js/adsbygoogle.js",
            "gtag('consent','default'",
            "ad_storage:'denied'",
            '<script defer src="/site/consent.js"></script>',
        ):
            if needle not in home:
                fails.append(f"home page missing {needle!r}")

        nested = (root / "public" / "site" / "tools" / "calc.html").read_text(encoding="utf-8")
        if "google-adsense-account" not in nested:
            fails.append("nested page under tools/ was skipped")

        ads = root / "public" / "ads.txt"
        if not ads.exists():
            fails.append("public/ads.txt was not written")
        else:
            body = ads.read_text(encoding="utf-8")
            if "google.com, pub-1234567890123456, DIRECT, f08c47fec0942fa0" not in body:
                fails.append(f"ads.txt line wrong: {body!r}")

        # idempotent: a second pass must not duplicate or change anything
        add_adsense.apply(root, CLIENT)
        home2 = (root / "public" / "site" / "index.html").read_text(encoding="utf-8")
        if home2 != home:
            fails.append("second run changed the page (not idempotent)")
        if home2.count("google-adsense-account") != 1:
            fails.append("second run duplicated the meta tag")

        # clearing the id strips the wiring and removes the generated ads.txt
        add_adsense.apply(root, None)
        home3 = (root / "public" / "site" / "index.html").read_text(encoding="utf-8")
        if "google-adsense-account" in home3 or "tm:consent-ui" in home3:
            fails.append("placeholders remained after clearing the publisher id")
        if ads.exists():
            fails.append("ads.txt survived after clearing the publisher id")

    # the shipped config must either be a placeholder (None) or a valid ca-pub
    # id, and read_client must agree with it
    import json as _json
    cfg = _json.loads((ROOT / "tools" / "adsense.json").read_text(encoding="utf-8"))
    client = add_adsense.read_client()
    if add_adsense.CLIENT_RE.match((cfg.get("client") or "").strip()):
        if client != cfg["client"].strip():
            fails.append("read_client did not return the configured ca-pub id")
    elif client is not None:
        fails.append("the placeholder client was treated as a real id")

    csp = (ROOT / "next.config.mjs").read_text(encoding="utf-8")
    for origin in ("googlesyndication.com", "doubleclick.net", "fundingchoicesmessages.google.com"):
        if origin not in csp:
            fails.append(f"next.config.mjs CSP is missing {origin} - AdSense would be blocked")
    if '"frame-src' not in csp:
        fails.append("next.config.mjs has no frame-src - ad iframes would fall back to 'self'")

    if fails:
        print("FAIL test_adsense")
        for f in fails:
            print(f"  - {f}")
        return 1

    print("PASS test_adsense (config-driven, idempotent, CSP permits AdSense)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
