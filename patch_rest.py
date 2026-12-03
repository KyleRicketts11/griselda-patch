#!/usr/bin/env python3
"""patch_rest.py -- her chat talks to google directly, no SDK needed.

The google-genai toolkit can't be installed on this phone (cryptography needs
a rust build android blocks), so chat_think_act's model call is rewired to a
plain REST request with urllib, the same way check_key.py works. Also drops
the GENAI_AVAILABLE gate inside chat_think_act, since the SDK is never coming.
The key rides in the x-goog-api-key header, never in the URL, and is never
printed. Backup: launch_dashboard.py.bak_rest
"""
import os, py_compile, shutil, sys

TARGET = os.environ.get("GR_TARGET") or os.path.expanduser(
    "~/griselda-brain/launch_dashboard.py")
BAK = TARGET + ".bak_rest"

OLD_GATE = '''    if not api_key or not GENAI_AVAILABLE:
        return None
'''
NEW_GATE = '''    if not api_key:
        return None
'''

OLD_CALL = '''        try:
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model=MODEL,
                contents=turns,
                config=types.GenerateContentConfig(system_instruction=sys_txt),
            )
            reply = (response.text or "").strip()
        except Exception:
            return None
'''
NEW_CALL = '''        try:
            reply = _gemini_rest(api_key, MODEL, sys_txt, turns)
        except Exception:
            return None
'''

REST_FUNC = '''def _gemini_rest(api_key, model, system_text, turns):
    """Talk to gemini over plain REST (no SDK). Tries her model first, then
    known flash fallbacks. Returns the reply text, or "" on any failure."""
    import json as _json
    import urllib.request as _ur
    import urllib.error as _ue
    wanted = [model, "gemini-2.0-flash", "gemini-flash-latest", "gemini-2.5-flash"]
    tried = []
    for m in wanted:
        if not m or m in tried:
            continue
        tried.append(m)
        url = ("https://generativelanguage.googleapis.com/v1beta/models/"
               + m + ":generateContent")
        payload = _json.dumps({
            "contents": turns,
            "systemInstruction": {"parts": [{"text": system_text}]},
        }).encode("utf-8")
        req = _ur.Request(url, data=payload, headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        })
        try:
            resp = _ur.urlopen(req, timeout=90)
            data = _json.loads(resp.read().decode("utf-8"))
        except _ue.HTTPError as e:
            if e.code in (400, 403, 404):
                continue
            return ""
        except Exception:
            return ""
        parts = []
        for cand in data.get("candidates", []):
            for p in cand.get("content", {}).get("parts", []):
                t = p.get("text", "")
                if t:
                    parts.append(t)
        out = "".join(parts).strip()
        if out:
            return out
    return ""


'''

def main():
    if not os.path.isfile(TARGET):
        print("patch_rest: FAIL, no", TARGET)
        return 1
    src = open(TARGET, encoding="utf-8").read()
    if "def _gemini_rest(" in src:
        print("patch_rest: already applied, nothing to do")
        return 0
    start = src.find("def chat_think_act(")
    end = src.find("def ask_gemini(user_msg, chat_history):")
    if start == -1 or end == -1 or end <= start:
        print("patch_rest: FAIL, chat_think_act region not found")
        return 1
    region = src[start:end]
    n1 = region.count(OLD_GATE)
    n2 = region.count(OLD_CALL)
    if n1 != 1 or n2 != 1:
        print("patch_rest: FAIL, expected 1 gate and 1 call, found", n1, "and", n2)
        return 1
    region = region.replace(OLD_GATE, NEW_GATE, 1)
    region = region.replace(OLD_CALL, NEW_CALL, 1)
    out = src[:start] + REST_FUNC + region + src[end:]
    shutil.copyfile(TARGET, BAK)
    open(TARGET, "w", encoding="utf-8").write(out)
    try:
        py_compile.compile(TARGET, doraise=True)
    except Exception as e:
        shutil.copyfile(BAK, TARGET)
        print("patch_rest: FAIL, compile check failed, restored backup:", e)
        return 1
    print("patch_rest: OK, chat now talks REST, no SDK needed (backup", os.path.basename(BAK) + ")")
    return 0

if __name__ == "__main__":
    sys.exit(main())
