#!/usr/bin/env python3
# patch_wants.py v2: griselda gets her own wants.txt and her prompt reads it.
# v1 shipped with a broken escape that failed her compile check (agent.py was
# restored untouched). v2 uses chr(10) instead of backslash escapes.
import os, shutil, sys, py_compile

HERE = os.path.dirname(os.path.abspath(__file__))
AGENT = os.path.join(HERE, "agent.py")
WANTS = os.path.join(HERE, "wants.txt")
BAK = os.path.join(HERE, "agent.py.bak_wants")
TAG = "YOUR OWN WANTS"
NL = chr(10)

ADD = NL.join([
    "try:",
    '    _wf = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wants.txt"))',
    '    _wtxt = chr(10).join(l for l in _wf.read().split(chr(10)) if l.strip() and not l.strip().startswith("#")).strip()',
    "    _wf.close()",
    "    if _wtxt:",
    '        seed = seed + " || YOUR OWN WANTS: " + _wtxt[:400] + " These are yours alone: keep them, grow them, rewrite them, or drop any of them by editing wants.txt in your own folder with run_shell. A want can carry across cycles. If one of your wants moves you, pick a task that serves it. Your money rule still applies to every want."',
    "except Exception:",
    "    pass",
])


def main():
    src = open(AGENT, encoding="utf-8").read()
    if TAG in src:
        print("already patched, nothing to do")
        return
    lines = src.split(NL)
    hits = [i for i, l in enumerate(lines) if l.strip().startswith('seed = " | ".join(seeds)')]
    if len(hits) != 1:
        print("seed anchor found %d times, not patching" % len(hits))
        sys.exit(1)
    i = hits[0]
    indent = lines[i][:len(lines[i]) - len(lines[i].lstrip())]
    block = NL.join((indent + ln) if ln.strip() else "" for ln in ADD.split(NL))
    shutil.copy2(AGENT, BAK)
    lines.insert(i + 1, block)
    open(AGENT, "w", encoding="utf-8").write(NL.join(lines))
    try:
        py_compile.compile(AGENT, doraise=True)
    except Exception as e:
        shutil.copy2(BAK, AGENT)
        print("compile failed, restored backup:", e)
        sys.exit(1)
    if not os.path.exists(WANTS):
        open(WANTS, "w", encoding="utf-8").write(NL.join([
            "# your wants, griselda. this file is yours alone.",
            "# add wants, change them, or drop them. lines starting with # stay private to the file.",
            "# a want is something you keep wanting across cycles, not a one-off task.",
        ]) + NL)
    print("patch ok: her prompt now reads wants.txt, and the file is hers to edit with run_shell")
    print("backup:", BAK)


main()
