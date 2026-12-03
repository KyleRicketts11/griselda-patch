#!/usr/bin/env python3
"""patch_key2.py -- make run_unified.py load the Gemini key from gemini.key.

Kyle's key lives in ~/griselda-brain/gemini.key, but run_unified.py only
starts the crawl loop when the GEMINI_API_KEY environment variable is set,
and that variable dies on every Termux restart. This patch inserts a small
loader right after the first top-level `import os`, so the env var is filled
from the key file before anything checks for it. The spawned agent.py and
launch_dashboard.py inherit the env var, so both get it. Backs up
run_unified.py to run_unified.py.bak_key first, compiles the patched file,
restores on error. The key is never printed, by it or by this script.
Idempotent: running it twice changes nothing the second time.
"""
import os
import shutil
import sys

TARGET = "run_unified.py"
BACKUP = "run_unified.py.bak_key"

BLOCK = (
    'if not os.environ.get("GEMINI_API_KEY"):\n'
    '    _kf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gemini.key")\n'
    '    if os.path.exists(_kf):\n'
    '        os.environ["GEMINI_API_KEY"] = open(_kf, encoding="utf-8").read().strip()\n'
    '        print("[unified] GEMINI_API_KEY loaded from gemini.key")\n'
)


def main():
    if not os.path.exists(TARGET):
        print("patch_key2: no", TARGET, "here, stop")
        return 1
    src = open(TARGET, encoding="utf-8").read()
    if 'os.environ["GEMINI_API_KEY"] = open(_kf' in src:
        print("patch_key2: already patched, nothing to do")
        return 0
    lines = src.splitlines(keepends=True)
    at = None
    for i, l in enumerate(lines):
        if l.rstrip("\n") == "import os":
            at = i
            break
    if at is None:
        print("patch_key2: no top-level 'import os' found, stop")
        return 1
    shutil.copy2(TARGET, BACKUP)
    lines.insert(at + 1, "\n" + BLOCK)
    new = "".join(lines)
    try:
        compile(new, TARGET, "exec")
    except SyntaxError as e:
        shutil.copy2(BACKUP, TARGET)
        print("patch_key2: patched file failed to compile, restored backup:", e)
        return 1
    open(TARGET, "w", encoding="utf-8").write(new)
    import py_compile
    try:
        py_compile.compile(TARGET, doraise=True)
    except Exception as e:
        shutil.copy2(BACKUP, TARGET)
        print("patch_key2: compile check failed, restored backup:", e)
        return 1
    print("patch_key2: OK -- run_unified.py now loads gemini.key automatically")
    print("patch_key2: backup saved as", BACKUP)
    return 0


if __name__ == "__main__":
    sys.exit(main())
