"""Anonymous smoke check. From repo root, optionally add the actual Vercel origin."""
import argparse
import hashlib
import re
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import urlopen, Request

ROOT = Path(__file__).resolve().parents[1]
REPO = 'GauravSRC/accessproof'


def get(url):
    with urlopen(Request(url, headers={"User-Agent": "AccessProof-public-verification"}), timeout=40) as response:
        if response.status != 200 or response.url.split('?')[0].rstrip('/') != url.rstrip('/'):
            raise RuntimeError("Unexpected status or redirect for " + url)
        return response.read()


def check_downloads(base):
    for ext in ("pdf", "docx"):
        file = "AccessProof_Proposal." + ext
        expected = (ROOT / "docs" / file).read_bytes()
        data = get(base + "/" + file)
        if data != expected:
            raise RuntimeError("Download mismatch for " + file)
        print("Verified", base + "/" + file, hashlib.sha256(data).hexdigest())


def check_site(base):
    base = base.rstrip("/")
    parts = urlparse(base)
    if parts.scheme != "https" or parts.path or parts.query or parts.fragment or not parts.hostname:
        raise ValueError("Supply a production HTTPS origin")
    html = get(base).decode()
    if "AccessProof" not in html or "AccessProof_Proposal.pdf" not in html:
        raise RuntimeError("Public landing page or proposal link missing")
    check_downloads(base + "/downloads")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--site")
    parser.add_argument("--ref", default="main")
    args = parser.parse_args()
    if not re.fullmatch(r"main|[a-f0-9]{7,40}", args.ref):
        parser.error("Use main or a Git SHA")
    url = "https://github.com/" + REPO
    if b"AccessProof_Proposal.pdf" not in get(url):
        raise RuntimeError("Public README missing or stale")
    print("Verified", url)
    check_downloads("https://raw.githubusercontent.com/" + REPO + "/" + args.ref + "/docs")
    if args.site:
        check_site(args.site)
