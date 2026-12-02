import os, shutil, py_compile

home = os.path.expanduser("~")
agent = os.path.join(home, "griselda-brain", "agent.py")
src = open(agent, "r", encoding="utf-8").read()

if "You also have run_shell" in src:
    print("already patched, nothing to do")
    raise SystemExit

lines = src.split(chr(10))
out = []
prompt_ok = accept_ok = False
for ln in lines:
    if (not prompt_ok) and ("You may read web pages with read_url" in ln):
        ln = ln.replace(
            "fill in forms when a task needs it.",
            "fill in forms when a task needs it. You also have run_shell: it runs one bash command on this phone and returns its output to you. Keep commands small, stay inside your own folder, and use action run_shell with a command field when you want it.",
            1,
        )
        prompt_ok = True
    elif (not accept_ok) and (ln.strip().startswith('if isinstance(act, dict) and act.get("action") in (')) and ('"edit_rules")' in ln):
        ln = ln.replace('"edit_rules")', '"edit_rules", "run_shell")', 1)
        accept_ok = True
    out.append(ln)

if not (prompt_ok and accept_ok):
    print("anchors missing: prompt=" + str(prompt_ok) + " accept=" + str(accept_ok) + " - nothing changed")
    raise SystemExit

bak = agent + ".bak_prompt"
shutil.copy2(agent, bak)
open(agent, "w", encoding="utf-8").write(chr(10).join(out) + chr(10))
try:
    py_compile.compile(agent, doraise=True)
    print("patch ok: she knows run_shell now")
    print("backup: agent.py.bak_prompt")
except Exception as e:
    shutil.copy2(bak, agent)
    print("compile check failed, agent.py restored: " + str(e))
