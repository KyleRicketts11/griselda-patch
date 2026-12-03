#!/usr/bin/env python3
"""check_key.py -- is her gemini key real, and which models can it use?
Prints no key, ever."""
import glob, json, os, re, urllib.request, urllib.error

BASE = os.path.expanduser("~/griselda-brain")
PAT = re.compile(r"(AIza[0-9A-Za-z_-]{30,}|AQ\.[0-9A-Za-z_-]{30,})")

key = os.environ.get("GEMINI_API_KEY")
if not key:
    for f in sorted(glob.glob(os.path.join(BASE, "*.key"))):
        t = open(f, encoding="utf-8", errors="ignore").read().strip()
        if t.startswith("AIza") or t.startswith("AQ."):
            key = t
            break
if not key:
    for f in sorted(glob.glob(os.path.join(BASE, "*"))):
        if not os.path.isfile(f) or os.path.getsize(f) > 500000:
            continue
        try:
            m = PAT.search(open(f, encoding="utf-8", errors="ignore").read())
        except Exception:
            continue
        if m:
            key = m.group(0)
            break
if not key:
    print("check_key: no key found anywhere, stop")
    raise SystemExit(1)
print("check_key: key loaded (never shown)")

H = {"x-goog-api-key": key, "Content-Type": "application/json"}
try:
    r = urllib.request.urlopen(
        urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models", headers=H),
        timeout=25)
    data = json.loads(r.read().decode())
    names = [m.get("name", "") for m in data.get("models", [])]
    flash = [n for n in names if "flash" in n]
    print("check_key: key is VALID, it can see", len(names), "models")
    print("check_key: flash models include:", ", ".join(m.split("/")[-1] for m in flash[:6]))
except urllib.error.HTTPError as e:
    detail = ""
    try:
        detail = json.loads(e.read().decode()).get("error", {}).get("message", "")[:120]
    except Exception:
        pass
    print("check_key: key REJECTED, HTTP", e.code, detail)
    raise SystemExit(1)
except Exception as e:
    print("check_key: network FAIL,", type(e).__name__, str(e)[:80])
    raise SystemExit(1)

model = "gemini-2.0-flash"
try:
    for l in open(os.path.join(BASE, "models.txt"), encoding="utf-8"):
        l = l.strip()
        if l and not l.startswith("#"):
            model = l.split()[-1]
            break
except Exception:
    pass
print("check_key: her configured model is", model)
body = json.dumps({"contents": [{"parts": [{"text": "say ok"}]}]}).encode()
req = urllib.request.Request(
    "https://generativelanguage.googleapis.com/v1beta/models/" + model + ":generateContent",
    data=body, headers=H)
try:
    r = urllib.request.urlopen(req, timeout=30)
    print("check_key: live reply on", model, "OK, status", r.status)
except urllib.error.HTTPError as e:
    detail = ""
    try:
        detail = json.loads(e.read().decode()).get("error", {}).get("message", "")[:120]
    except Exception:
        pass
    print("check_key: live reply on", model, "HTTP", e.code, detail)
except Exception as e:
    print("check_key: live reply FAIL,", type(e).__name__, str(e)[:80])
