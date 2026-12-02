# Google Antigravity TOS update (Nov 30 2026)

Source: https://9to5google.com/2026/11/30/google-antigravity-terms-account-bans/

What changed:
- Violations now suspend Antigravity access only, with an appeal path. No impact on the broader Google account (gmail etc. stays safe).
- Allowed: running the unmodified Antigravity harness through supported interfaces: wrapping it with a third-party UI (agent client protocol), calling it as a tool or subagent from another harness, CLI headless mode, custom agents, MCP servers, skills, rules, hooks, plugins.
- Not allowed: modifying or bypassing the Antigravity runtime, repurposing the harness as a raw model proxy for an external agent loop or inference backend, or sharing/pooling/reselling entitlements across multiple users.

Why it matters for this stack: wrapping Antigravity or the Gemini harnesses is explicitly legal in the supported patterns above, and a violation can no longer cost the Google account behind the griselda Gemini key. No raw-proxy shortcut though.
