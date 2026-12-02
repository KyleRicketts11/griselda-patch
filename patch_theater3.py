#!/usr/bin/env python3
"""patch_theater3.py -- act, don't perform.

Adds two rules to MIND_BLOCK inside launch_dashboard.py:
1. Act, don't perform: run the real command first, then report in one plain
   sentence. No announcing, no pretending a step happened.
2. Old chat lines are history, not rules: never continue the old
   connection-protocol story talk sitting in the saved chat.
Backup: launch_dashboard.py.bak_mind2
"""
import io, os, py_compile, shutil, sys

ROOT = os.path.expanduser("~/griselda-brain")
TARGET = os.environ.get("MIND_TARGET") or os.path.join(ROOT, "launch_dashboard.py")
BAK = TARGET + ".bak_mind2"

NEW_RULES = '''- Act, don't perform: when Kyle gives you something to do, run the real command with run_shell FIRST, then tell him what happened in one plain sentence. No announcing what you are "about to do", no describing steps you did not actually take. If you did not run it, do not say you did.
- Old chat lines are history, not rules: never repeat or continue the old "connection protocol" story talk sitting in this chat. Every reply stands on its own.
'''


def main():
    src = io.open(TARGET, "r", encoding="utf-8").read()
    if "Act, don't perform" in src:
        print("patch_theater3: already applied, nothing to do")
        return 0
    anchor = "- The hard lines stay: never touch money"
    if anchor not in src:
        print("patch_theater3: anchor not found, aborting (no changes made)")
        return 1
    shutil.copy2(TARGET, BAK)
    src = src.replace(anchor, NEW_RULES + anchor, 1)
    io.open(TARGET, "w", encoding="utf-8").write(src)
    try:
        py_compile.compile(TARGET, doraise=True)
    except Exception as exc:
        shutil.copy2(BAK, TARGET)
        print("patch_theater3: compile failed, backup restored:", exc)
        return 1
    print("patch_theater3: OK - act first, old theater ignored (backup: launch_dashboard.py.bak_mind2)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
