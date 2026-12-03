#!/usr/bin/env python3
"""patch_key.py -- give her chat a real key again.

launch_dashboard.py reads GEMINI_API_KEY from the environment only. A fresh
Termux session has no key, so her brain call comes back empty and the chat
falls back to the old canned line. This rewires every chat endpoint to use the
same finder the rest of her stack uses: env var first, then *.key files, then
a scan of her own files for a Google AI Studio key (AIza...). The key is never
printed, never copied anywhere, never sent anywhere.
"""
import glob, os, re, shutil, sys

BASE = os.path.expanduser("~/griselda-brain")
DASH = os.path.join(BASE, "launch_dashboard.py")
OLD = 'api_key = os.environ.get("GEMINI_API_KEY")'
NEW = 'api_key = find_gemini_key_anywhere()'

FUNC = '''

def find_gemini_key_anywhere():
    """GEMINI_API_KEY env var, then *.key files, then a scan of her own files.
    Same rules as lead_demo.find_key. Never logs or prints the key."""
    import glob as _glob, re as _re
    _base = os.path.expanduser("~/griselda-brain")
    try:
        env = os.environ.get("GEMINI_API_KEY")
        if env:
            return env
    except Exception:
        pass
    try:
        for f in sorted(_glob.glob(os.path.join(_base, "*.key"))):
            try:
                t = open(f, encoding="utf-8", errors="ignore").read().strip()
            except Exception:
                continue
            if t.startswith("AIza"):
                return t
    except Exception:
        pass
    try:
        for f in sorted(_glob.glob(os.path.join(_base, "*"))):
            if not os.path.isfile(f):
                continue
            try:
                if os.path.getsize(f) > 500000:
                    continue
                t = open(f, encoding="utf-8", errors="ignore").read()
            except Exception:
                continue
            m = _re.search(r"AIza[0-9A-Za-z_-]{30,}", t)
            if m:
                return m.group(0)
    except Exception:
        pass
    return None
'''

def find_key_here():
    env = os.environ.get("GEMINI_API_KEY")
    if env:
        return "env"
    for f in sorted(glob.glob(os.path.join(BASE, "*.key"))):
        try:
            t = open(f, encoding="utf-8", errors="ignore").read().strip()
        except Exception:
            continue
        if t.startswith("AIza"):
            return "key file: " + os.path.basename(f)
    for f in sorted(glob.glob(os.path.join(BASE, "*"))):
        if not os.path.isfile(f) or f == os.path.abspath(__file__):
            continue
        if os.path.getsize(f) > 500000:
            continue
        try:
            t = open(f, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        if re.search(r"AIza[0-9A-Za-z_-]{30,}", t):
            return "inside: " + os.path.basename(f)
    return None

def main():
    if not os.path.isfile(DASH):
        print("patch_key: FAIL, no", DASH)
        return 1
    src = open(DASH, encoding="utf-8").read()
    bak = DASH + ".bak_key"
    shutil.copyfile(DASH, bak)
    n = src.count(OLD)
    if n == 0 and NEW in src:
        print("patch_key: already applied, nothing to do")
        return 0
    if n == 0:
        print("patch_key: FAIL, no env lookup found to rewire")
        return 1
    out = src.replace(OLD, NEW)
    if "def find_gemini_key_anywhere(" not in out:
        anchor = "GENAI_AVAILABLE = False"
        if anchor not in out:
            print("patch_key: FAIL, no insertion point found")
            return 1
        out = out.replace(anchor, anchor + FUNC, 1)
    open(DASH, "w", encoding="utf-8").write(out)
    try:
        import py_compile
        py_compile.compile(DASH, doraise=True)
    except Exception as e:
        shutil.copyfile(bak, DASH)
        print("patch_key: FAIL, compile check failed, restored backup:", e)
        return 1
    where = find_key_here()
    print("patch_key: OK,", n, "endpoints rewired, backup", os.path.basename(bak))
    print("patch_key: key source:", where or "NOT FOUND")
    if not where:
        print("patch_key: chat will still fall back until a key exists; tell Fo")
    return 0

if __name__ == "__main__":
    sys.exit(main())
