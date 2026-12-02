#!/usr/bin/env python3
# patch_wants.py: give griselda her own wants file, and make her prompt read it.
# wants.txt is hers: she keeps, grows, rewrites or drops wants herself (run_shell).
import os, shutil, sys, py_compile

HERE = os.path.dirname(os.path.abspath(__file__))
AGENT = os.path.join(HERE, "agent.py")
WANTS = os.path.join(HERE, "wants.txt")
BAK = os.path.join(HERE, "agent.py.bak_wants")
TAG = "YOUR OWN WANTS"

ADD = '''try:
    _wf = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wants.txt"))
    _wtxt = "\n".join(l for l in _wf.read().split("\n") if l.strip() and not l.strip().startswith("#")).strip()
    _wf.close()
    if _wtxt:
        seed = seed + " || YOUR OWN WANTS: " + _wtxt[:400] + " These are yours alone: keep them, grow them, rewrite them, or drop any of them by editing wants.txt in your own folder with run_shell. A want can carry across cycles. If one of your wants moves you, pick today's task to serve it. Your money rule still applies to every want."
except Exception:
    pass'''


def main():
    src = open(AGENT, encoding="utf-8").read()
    if TAG in src:
        print("already patched, nothing to do")
        return
    lines = src.split("\n")
    hits = [i for i, l in enumerate(lines) if l.strip().startswith('seed = " | ".join(seeds)')]
    if len(hits) != 1:
        print("seed anchor found %d times, not patching" % len(hits))
        sys.exit(1)
    i = hits[0]
    indent = lines[i][:len(lines[i]) - len(lines[i].lstrip())]
    block = "\n".join((indent + ln) if ln.strip() else "" for ln in ADD.split("\n"))
    shutil.copy2(AGENT, BAK)
    lines.insert(i + 1, block)
    open(AGENT, "w", encoding="utf-8").write("\n".join(lines))
    try:
        py_compile.compile(AGENT, doraise=True)
    except Exception as e:
        shutil.copy2(BAK, AGENT)
        print("compile failed, restored backup:", e)
        sys.exit(1)
    if not os.path.exists(WANTS):
        open(WANTS, "w", encoding="utf-8").write(
            "# your wants, griselda. this file is yours alone.\n"
            "# add wants, change them, or drop them. lines starting with # stay private to the file.\n"
            "# a want is something you keep wanting across cycles, not a one-off task.\n"
        )
    print("patch ok: her prompt now reads wants.txt, and the file is hers to edit with run_shell")
    print("backup:", BAK)


main()
