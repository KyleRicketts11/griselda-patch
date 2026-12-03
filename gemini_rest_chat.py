import json, os, sys, urllib.request, urllib.error

# Model lives in one config variable; change it here only.
MODEL = "gemini-3.5-flash"
API_URL = ("https://generativelanguage.googleapis.com/v1beta/models/"
           + MODEL + ":generateContent")


def gemini_chat(prompt, system_text=None, timeout=30):
    """One Gemini chat call over REST with urllib, no SDK.
    Key comes from the GEMINI_API_KEY environment variable and is never
    printed or logged. Returns the reply text, or None on any failure."""
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        print("gemini_chat: no GEMINI_API_KEY in this shell")
        return None
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}]}
    if system_text:
        body["systemInstruction"] = {"parts": [{"text": system_text}]}
    req = urllib.request.Request(
        API_URL,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": key,
        },
    )
    try:
        resp = urllib.request.urlopen(req, timeout=timeout)
        data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        # Google puts the real reason (bad key, quota, model name) in the body.
        print("gemini_chat: HTTP", e.code, "body:")
        print(e.read().decode("utf-8", errors="replace")[:600])
        return None
    except Exception as e:
        print("gemini_chat: request failed:", type(e).__name__, e)
        return None
    parts = []
    for cand in data.get("candidates", []):
        for p in cand.get("content", {}).get("parts", []):
            t = p.get("text", "")
            if t:
                parts.append(t)
    return "".join(parts).strip() or None


if __name__ == "__main__":
    prompt = sys.argv[1] if len(sys.argv) > 1 else "say ok"
    print(gemini_chat(prompt))
