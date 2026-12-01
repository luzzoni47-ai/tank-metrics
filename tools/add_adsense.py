#!/usr/bin/env python3
"""Wire Google AdSense into the built site from a single config file.

One publisher ID in `tools/adsense.json` is all it takes:

    {"client": "ca-pub-1234567890123456"}

When that ID is a real `ca-pub-` plus 16 digits, this tool, for every page
under `public/site/`:

  * adds `<meta name="google-adsense-account">` (site-ownership verification),
  * adds the async AdSense loader (Auto ads read this and place the units),
  * adds the Google consent-mode v2 default (ads denied until the visitor
    agrees) ahead of the GA4 `gtag('config')`,
  * adds the consent banner script `/site/consent.js`,

and writes `public/ads.txt` with the matching `pub-` line. While the ID is
still the placeholder, all of the above is stripped, so an un-configured
checkout ships exactly what it shipped before.

Idempotent: every injected block is fenced with `<!-- tm:... -->` markers and
rewritten in place, never duplicated.

    python3 tools/add_adsense.py           # apply to public/site
    python3 tools/add_adsense.py --check   # exit 1 unless configured + applied
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "tools" / "adsense.json"

CLIENT_RE = re.compile(r"^ca-pub-\d{16}$")

HEAD_OPEN, HEAD_CLOSE = "<!-- tm:adsense -->", "<!-- /tm:adsense -->"
BODY_OPEN, BODY_CLOSE = "<!-- tm:consent-ui -->", "<!-- /tm:consent-ui -->"
HEAD_RE = re.compile(re.escape(HEAD_OPEN) + r".*?" + re.escape(HEAD_CLOSE), re.S)
BODY_RE = re.compile(re.escape(BODY_OPEN) + r".*?" + re.escape(BODY_CLOSE), re.S)

ADS_TXT_MARK = "# managed by tools/add_adsense.py"


def read_client(path: Path = CONFIG) -> str | None:
    """Return the configured ca-pub id, or None while it is a placeholder."""
    try:
        cfg = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    client = (cfg.get("client") or "").strip()
    return client if CLIENT_RE.match(client) else None


def head_block(client: str) -> str:
    return (
        HEAD_OPEN
        + f'<meta name="google-adsense-account" content="{client}">'
        + "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
        "gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',"
        "ad_personalization:'denied',analytics_storage:'granted'});</script>"
        + f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={client}" crossorigin="anonymous"></script>'
        + HEAD_CLOSE
    )


def body_block() -> str:
    return BODY_OPEN + '<script defer src="/site/consent.js"></script>' + BODY_CLOSE


def strip_blocks(text: str) -> str:
    return BODY_RE.sub("", HEAD_RE.sub("", text))


def insert_head(text: str, block: str) -> str:
    if "<meta charset" in text:
        i = text.index("<meta charset")
        j = text.index(">", i) + 1
        return text[:j] + block + text[j:]
    if "<head>" in text:
        return text.replace("<head>", "<head>" + block, 1)
    return text


def insert_body(text: str, block: str) -> str:
    if "</body>" in text:
        return text.replace("</body>", block + "</body>", 1)
    return text + block


def apply(root: Path, client: str | None, write: bool = True) -> dict:
    site = root / "public" / "site"
    files = sorted(site.rglob("*.html"))
    changed = 0
    for f in files:
        text = f.read_text(encoding="utf-8")
        clean = strip_blocks(text)
        if client:
            out = insert_body(insert_head(clean, head_block(client)), body_block())
        else:
            out = clean
        if out != text:
            changed += 1
            if write:
                f.write_text(out, encoding="utf-8")

    txt = root / "public" / "ads.txt"
    if client:
        pub = client[len("ca-"):]
        if write:
            txt.write_text(
                f"{ADS_TXT_MARK}\ngoogle.com, {pub}, DIRECT, f08c47fec0942fa0\n",
                encoding="utf-8",
            )
    elif txt.exists() and txt.read_text(encoding="utf-8").startswith(ADS_TXT_MARK):
        if write:
            txt.unlink()

    return {"files": len(files), "changed": changed, "configured": bool(client)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true",
                    help="do not write; exit 1 unless configured and applied everywhere")
    args = ap.parse_args(argv)

    client = read_client()
    stats = apply(ROOT, client, write=not args.check)

    if args.check:
        if not client:
            print("adsense: not configured (tools/adsense.json client is still a placeholder)")
            return 1
        missing = [str(f.relative_to(ROOT)) for f in sorted((ROOT / "public" / "site").rglob("*.html"))
                   if "google-adsense-account" not in f.read_text(encoding="utf-8")]
        if missing:
            print(f"adsense: {len(missing)} page(s) missing the tag, e.g. {missing[:3]}")
            return 1
        if not (ROOT / "public" / "ads.txt").exists():
            print("adsense: public/ads.txt is missing")
            return 1
        print(f"adsense: configured as {client}; all {stats['files']} pages carry the tag and ads.txt exists")
        return 0

    if client:
        print(f"adsense: configured as {client}; {stats['changed']} of {stats['files']} page(s) updated")
    else:
        print(f"adsense: not configured; {stats['changed']} of {stats['files']} page(s) cleaned")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
