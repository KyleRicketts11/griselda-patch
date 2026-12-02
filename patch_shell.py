# patch_shell.py - gives griselda a run_shell tool: real bash in termux, every run logged
# run: python ~/griselda-brain/patch_shell.py
import os, shutil, sys, py_compile

HOME = os.path.expanduser("~/griselda-brain")
PATH = os.path.join(HOME, "agent.py")
src = open(PATH, encoding="utf-8").read()
if "run_shell" in src:
    print("agent.py already has run_shell, nothing to do")
    sys.exit(0)

lines = src.split(chr(10))
target_idx = None
indent = "    "
for i, ln in enumerate(lines):
    if 'elif action == "queue_task":' in ln:
        target_idx = i
        indent = ln[:len(ln) - len(ln.lstrip())]
        break
if target_idx is None:
    print("could not find the dispatcher, no changes made")
    sys.exit(1)

payload = "task"
for j in range(target_idx + 1, min(target_idx + 7, len(lines))):
    if ".get(" in lines[j]:
        head = lines[j].split(".get(")[0]
        tok = head.split()[-1]
        payload = tok.split("(")[-1]
        break

inner = indent + "    "
b = []
b.append(inner + 'elif action == "run_shell":')
b.append(inner + '    cmd = str(' + payload + '.get("command") or ' + payload + '.get("target") or "").strip()')
b.append(inner + '    if not cmd:')
b.append(inner + '        return "(run_shell refused: no command given)"')
b.append(inner + '    import datetime as _dt')
b.append(inner + '    import os as _os')
b.append(inner + '    try:')
b.append(inner + '        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=90)')
b.append(inner + '        out = ((r.stdout or "") + (r.stderr or "")).strip()[:2000]')
b.append(inner + '        _log = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "shell_log.txt")')
b.append(inner + '        with open(_log, "a", encoding="utf-8") as _f:')
b.append(inner + '            _f.write(_dt.datetime.now().strftime("%Y-%m-%d %H:%M") + " | " + cmd + chr(10))')
b.append(inner + '        return out if out else "(done, no output)"')
b.append(inner + '    except subprocess.TimeoutExpired:')
b.append(inner + '        return "(run_shell timed out after 90s)"')
b.append(inner + '    except Exception as _e:')
b.append(inner + '        return "(run_shell error: " + str(_e) + ")"')

shutil.copy2(PATH, PATH + ".bakshell")
new_src = src.replace("allowed = (", 'allowed = ("run_shell", ', 1)
if new_src == src:
    shutil.copy2(PATH + ".bakshell", PATH)
    print("could not find the allowlist, no changes made")
    sys.exit(1)

lines = new_src.split(chr(10))
target_idx = None
for i, ln in enumerate(lines):
    if 'elif action == "queue_task":' in ln:
        target_idx = i
        break
lines[target_idx:target_idx] = b
new_src = chr(10).join(lines)
open(PATH, "w", encoding="utf-8").write(new_src)

try:
    py_compile.compile(PATH, doraise=True)
except Exception as e:
    shutil.copy2(PATH + ".bakshell", PATH)
    print("compile check failed, agent.py restored:", e)
    sys.exit(1)

note = "new tool available: run_shell - set the task command field to a bash command and she runs it herself in termux, every run is logged in shell_log.txt (added by patch_shell 2026-12-02)"
with open(os.path.join(HOME, "brain_notes.txt"), "a", encoding="utf-8") as f:
    f.write(note + chr(10))
print("patched ok: run_shell is in her tools now, compile check passed, backup at agent.py.bakshell")
