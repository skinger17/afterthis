#!/usr/bin/env python3
"""Put the SHA-256 of the page's one inline script into its Content-Security-Policy.

Usage: python3 tools/csp-hash.py app/index.html
Run it after every change to the script. It replaces SCRIPT_HASH or the old hash.
"""
import base64, hashlib, re, sys

path = sys.argv[1]
html = open(path, encoding="utf-8").read()
scripts = re.findall(r"<script>(.*?)</script>", html, re.S)
if len(scripts) != 1:
    sys.exit(f"expected exactly one inline <script>, found {len(scripts)}")
digest = base64.b64encode(hashlib.sha256(scripts[0].encode("utf-8")).digest()).decode()
html, n = re.subn(r"script-src 'sha256-[^']*'", f"script-src 'sha256-{digest}'", html)
if n != 1:
    sys.exit("could not find the script-src entry")
open(path, "w", encoding="utf-8").write(html)
print(digest)
