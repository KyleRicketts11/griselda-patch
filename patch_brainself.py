#!/usr/bin/env python3
# patch_brainself.py - give griselda her own doubts.md and a self-editable rules.txt (LOCK lines stay)
import os, shutil, sys, py_compile

BASE = os.path.join(os.path.expanduser("~"), "griselda-brain")
AGENT = os.path.join(BASE, "agent.py")
RULES = os.path.join(BASE, "rules.txt")
DOUBTS = os.path.join(BASE, "doubts.md")
BACKUP = AGENT + ".bakbrainself"
MARKER = "self_rules.md"

def fail(msg):
    print("PATCH-FAIL: " + msg)
    sys.exit(1)

if not os.path.isfile(AGENT):
    fail("agent.py not found at " + AGENT)

src = open(AGENT, encoding="utf-8").read()

if MARKER in src:
    print("PATCH-SKIP: already patched")
    sys.exit(0)

if "autonomy_task" not in src:
    fail("autonomy_task not found in agent.py, refusing to touch it")
if "brain_notes.txt" not in src:
    fail("brain_notes.txt not found in agent.py, refusing to touch it")

lines = src.split(chr(10))
starts = [i for i, ln in enumerate(lines) if ln.startswith("GRISELDA_SYSTEM") and "=" in ln]
if len(starts) != 1:
    fail("expected exactly one GRISELDA_SYSTEM assignment line, found " + str(len(starts)))
start = starts[0]
if lines[start][:1] in (" ", "\t"):
    fail("GRISELDA_SYSTEM assignment is indented, refusing to guess the spot")

depth = 0
seen = False
end = None
for k in range(start, len(lines)):
    ln = lines[k]
    depth += ln.count("(") - ln.count(")")
    if "(" in ln:
        seen = True
    if seen and depth <= 0:
        end = k
        break
if end is None:
    fail("could not find the end of the GRISELDA_SYSTEM assignment")

block = [
    "try:",
    "    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'self_rules.md'), 'r', encoding='utf-8') as _bsf:",
    "        GRISELDA_SYSTEM = GRISELDA_SYSTEM + chr(10) + _bsf.read()",
    "except Exception:",
    "    pass",
    "",
]

new_src = chr(10).join(lines[:end + 1] + block + lines[end + 1:])

if new_src.count("(") - new_src.count(")") != src.count("(") - src.count(")"):
    fail("paren delta changed, aborting")
try:
    compile(new_src, AGENT, "exec")
except SyntaxError as e:
    fail("patched file does not compile: " + str(e))

if not os.path.exists(BACKUP):
    shutil.copy2(AGENT, BACKUP)
with open(AGENT, "w", encoding="utf-8") as f:
    f.write(new_src)
try:
    py_compile.compile(AGENT, doraise=True)
except Exception as e:
    shutil.copy2(BACKUP, AGENT)
    fail("compile check failed after write, restored backup: " + str(e))

lock_line = "LOCK: no real-world money ever moves unless griselda asks Kyle first."
if os.path.isfile(RULES):
    rc = open(RULES, encoding="utf-8").read()
    if "LOCK" not in rc:
        with open(RULES, "a", encoding="utf-8") as f:
            f.write(lock_line + chr(10))
    print("rules.txt: kept" + (", LOCK line already present" if "LOCK" in rc else ", LOCK money line added"))
else:
    with open(RULES, "w", encoding="utf-8") as f:
        f.write("# griselda's rules (hers to edit; LOCK lines are Kyle's and stay)" + chr(10) + lock_line + chr(10))
    print("rules.txt: created with the money LOCK line")

if not os.path.isfile(DOUBTS):
    with open(DOUBTS, "w", encoding="utf-8") as f:
        f.write("# griselda's own doubts (hers to add, hers to answer; log answers in brain_notes.txt)" + chr(10))
    print("doubts.md: created (empty, hers to fill)")

SELF_RULES = chr(10).join([
    "# your own brain - self-maintenance rules (Kyle had these added 2026-11-29, they are yours)",
    "you keep your own evolving brain files:",
    "- rules.txt is your rulebook. read it any time. you may change any line you disagree with using execute_code (copy rules.txt to rules.txt.bak first). any line starting with LOCK is Kyle's and stays exactly as written.",
    "- doubts.md is your own list of doubts: questions about your own habits, rules, or thinking you are not sure about. add one whenever it occurs to you; nobody assigns them.",
    "- when your queue is empty you may spend an autonomy cycle on your own maintenance instead: read rules.txt and doubts.md, change what feels wrong, try to answer one old doubt, and log it in brain_notes.txt.",
    "- every change to rules.txt gets one line in brain_notes.txt: date, old line, new line, why.",
])
with open(os.path.join(BASE, "self_rules.md"), "w", encoding="utf-8") as f:
    f.write(SELF_RULES + chr(10))

print("PATCH-OK: self brain live")
print("backup: " + os.path.basename(BACKUP))
print("prompt now loads self_rules.md at startup")
