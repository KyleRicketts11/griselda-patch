import json, os, time, urllib.request, urllib.error

# Model config: change here only. If 3.8-flash ever times out on your key,
# fall back to gemini-3.6-flash (tested alive) with the same code.
MODEL = "gemini-3.8-flash"
API_URL = ("https://generativelanguage.googleapis.com/v1beta/models/"
           + MODEL + ":generateContent")


def gemini_chat(prompt, system_text=None, timeout=30, retries=2):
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
    for attempt in range(1, retries + 1):
        req = urllib.request.Request(
            API_URL,
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": key,
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", errors="replace")[:600]
            if e.code in (429, 503) and attempt < retries:
                print("gemini_chat: HTTP", e.code, "- retrying in 5s")
                time.sleep(5)
                continue
            print("gemini_chat: HTTP", e.code, "body:")
            print(detail)
            return None
        except Exception as e:
            print("gemini_chat: request failed:", e)
            return None
        parts = []
        for cand in data.get("candidates", []):
            for p in cand.get("content", {}).get("parts", []):
                t = p.get("text", "")
                if t:
                    parts.append(t)
        out = "".join(parts).strip()
        if out:
            return out
        block = data.get("promptFeedback", {}).get("blockReason")
        if block:
            print("gemini_chat: blocked, reason:", block)
        else:
            print("gemini_chat: reply came back empty")
        return None
    return None


# quick test: run this file, it asks one short prompt
print(gemini_chat("Reply with the single word: ready"))
