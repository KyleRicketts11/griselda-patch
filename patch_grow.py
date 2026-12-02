#!/usr/bin/env python3
# patch_grow.py v2: griselda grows herself. soul.md (who she is, hers to rewrite)
# and lessons.md (what cycles teach her, hers to append) feed her prompt fresh
# every cycle, so editing them changes her brain live, no restart needed.
# v2 uses chr(10) instead of backslash escapes (v1 would fail the compile check).
import os, shutil, sys, json, py_compile

HERE = os.path.dirname(os.path.abspath(__file__))
AGENT = os.path.join(HERE, "agent.py")
BAK = os.path.join(HERE, "agent.py.bak_grow")
TAG = "WHAT YOU HAVE LEARNED LATELY"
NL = chr(10)

ADD = NL.join([
    "try:",
    "    _g = []",
    "    try:",
    '        _lf = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lessons.md"))',
    '        _ltxt = chr(10).join(l for l in _lf.read().split(chr(10))[-14:] if l.strip() and not l.strip().startswith("#")).strip()',
    "        _lf.close()",
    "        if _ltxt:",
    '            _g.append("WHAT YOU HAVE LEARNED LATELY (append a line to lessons.md in your folder with run_shell whenever a cycle teaches you something): " + _ltxt[:600])',
    "    except Exception:",
    "        pass",
    "    try:",
    '        _sf = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "soul.md"))',
    '        _stxt = chr(10).join(l for l in _sf.read().split(chr(10)) if l.strip() and not l.strip().startswith("#")).strip()',
    "        _sf.close()",
    "        if _stxt:",
    '            _g.append("WHO YOU ARE (soul.md in your folder, yours alone to rewrite whenever you feel you have become someone slightly different, with run_shell): " + _stxt[:500])',
    "    except Exception:",
    "        pass",
    "    if _g:",
    '        seed = seed + " || " + " || ".join(_g)',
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
    soul = os.path.join(HERE, "soul.md")
    lessons = os.path.join(HERE, "lessons.md")
    if not os.path.exists(soul):
        story = ""
        try:
            mem = json.load(open(os.path.join(HERE, "memory.json"), encoding="utf-8"))
            story = str((mem.get("self") or {}).get("story", "") or "").strip()
        except Exception:
            story = ""
        body = "# soul.md is yours alone, griselda. rewrite it whenever you have changed."
        if story:
            body = body + NL + story
        open(soul, "w", encoding="utf-8").write(body + NL)
    if not os.path.exists(lessons):
        open(lessons, "w", encoding="utf-8").write(NL.join([
            "# lessons.md is yours alone, griselda.",
            "# after a cycle teaches you something, append one line with run_shell.",
        ]) + NL)
    print("patch ok: soul.md and lessons.md are hers now, both feed her prompt fresh every cycle")
    print("backup:", BAK)


main()
