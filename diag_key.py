#!/usr/bin/env python3
"""diag_key.py -- find out why her chat still falls back. Prints no key, ever."""
import glob, os, re, urllib.request, urllib.error

BASE = os.path.expanduser("~/griselda-brain")
PAT = re.compile(r"AIza[0-9A-Za-z_-]{30,}")

print("diag_key: step 1, env var GEMINI_API_KEY:", "present" if os.environ.get("GEMINI_API_KEY") else "ABSENT")

keyfiles = [f for f in sorted(glob.glob(os.path.join(BASE, "*.key")))
            if open(f, encoding="utf-8", errors="ignore").read().strip().startswith("AIza")]
print("diag_key: step 2, *.key files holding a gemini key:", [os.path.basename(f) for f in keyfiles] or "none")

hits = []
for f in sorted(glob.glob(os.path.join(BASE, "*"))):
    if not os.path.isfile(f):
        continue
    try:
        if os.path.getsize(f) > 500000:
            continue
        t = open(f, encoding="utf-8", errors="ignore").read()
    except Exception:
        continue
    if PAT.search(t):
        hits.append(os.path.basename(f))
print("diag_key: step 3, other files holding a gemini key:", hits[:5] or "none")

key = None
if os.environ.get("GEMINI_API_KEY"):
    key = os.environ["GEMINI_API_KEY"]
elif keyfiles:
    key = open(keyfiles[0], encoding="utf-8", errors="ignore").read().strip()
elif hits:
    key = PAT.search(open(os.path.join(BASE, hits[0]), encoding="utf-8", errors="ignore").read()).group(0)
print("diag_key: step 4, key resolved:", "yes" if key else "NO KEY FOUND ANYWHERE")

try:
    import google.generativeai
    print("diag_key: step 5, gemini sdk import: OK")
except Exception as e:
    print("diag_key: step 5, gemini sdk import: FAIL,", type(e).__name__, str(e)[:80])

if key:
    url = ("https://generativelanguage.googleapis.com/v1beta/models/"
           "gemini-2.0-flash:generateContent?key=" + key)
    body = ('{"contents":[{"parts":[{"text":"say ok"}]}]}').encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    try:
        r = urllib.request.urlopen(req, timeout=20)
        print("diag_key: step 6, live gemini call: OK, status", r.status)
    except urllib.error.HTTPError as e:
        print("diag_key: step 6, live gemini call: HTTP", e.code, "(429 = quota gone, 403 = key bad)")
    except Exception as e:
        print("diag_key: step 6, live gemini call: FAIL,", type(e).__name__, str(e)[:80])
