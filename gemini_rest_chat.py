import json, os, time, urllib.request, urllib.error

# Model config: change here only.
# If 3.8-flash 404s, the code hops to the fallback below.
MODEL = "gemini-3.8-flash"
FALLBACK_MODEL = "gemini-3.6-flash"
API_BASE = "https://generativelanguage.googleapis.com/v1beta/models/"


def gemini_chat(prompt, system_text=None, timeout=30, retries=3):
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
    model = MODEL
    for attempt in range(1, retries + 1):
        req = urllib.request.Request(
            API_BASE + model + ":generateContent",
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
            if e.code == 404 and model != FALLBACK_MODEL:
                print("gemini_chat: HTTP 404, switching to", FALLBACK_MODEL)
                model = FALLBACK_MODEL
                continue
            if e.code in (429, 503) and attempt < retries:
                wait = 5 * attempt
                print("gemini_chat: HTTP", e.code, "- retrying in", wait, "s")
                time.sleep(wait)
                continue
            print("gemini_chat: HTTP", e.code, "body:")
            print(detail)
            return None
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < retries:
                wait = 5 * attempt
                print("gemini_chat: connection dropped, retrying in", wait, "s")
                time.sleep(wait)
                continue
            print("gemini_chat: connection failed:", e)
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
