import os, shutil, py_compile

RUN_SHELL_DEF = chr(10).join([
    "def run_shell_command(command):",
    "    # run_shell: real bash inside termux, every command logged (patch_shell2)",
    "    cmd = str(command).strip()",
    "    if not cmd:",
    '        return "(run_shell refused: empty command)"',
    "    import subprocess as _sp",
    '    _log = __import__("os").path.expanduser("~/griselda-brain/shell_log.txt")',
    "    try:",
    '        with open(_log, "a", encoding="utf-8") as _f:',
    '            _f.write(time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()) + " " + cmd + chr(10))',
    "    except Exception:",
    "        pass",
    "    try:",
    '        _r = _sp.run(["bash", "-c", cmd], capture_output=True, text=True, timeout=60)',
    '        _out = (_r.stdout or "") + ((_r.stderr and (chr(10) + _r.stderr)) or "")',
    '        return ("exit " + str(_r.returncode) + ": " + _out.strip())[:2000]',
    "    except _sp.TimeoutExpired:",
    '        return "(run_shell timed out after 60s)"',
    "    except Exception as _e:",
    '        return "(run_shell failed: " + str(_e) + ")"',
])

home = os.path.expanduser("~")
agent = os.path.join(home, "griselda-brain", "agent.py")
src = open(agent, "r", encoding="utf-8").read()
if "def run_shell_command" in src:
    print("already patched, nothing to do")
    raise SystemExit
lines = src.split(chr(10))
out = []
allow_ok = args_ok = tool_ok = def_ok = False
i = 0
while i < len(lines):
    ln = lines[i]
    if (not allow_ok) and ln.strip().startswith('allowed = ("read_url"') and ("run_shell" not in ln):
        out.append(ln.replace('"execute_code")', '"execute_code", "run_shell")'))
        allow_ok = True
    elif (not args_ok) and ln.strip() == 'elif action == "queue_task":':
        ind = ln[:len(ln) - len(ln.lstrip())]
        out.append(ind + 'elif action == "run_shell":')
        out.append(ind + '    tool_args = {"command": str(plan.get("command") or plan.get("target") or idea)}')
        out.append(ln)
        args_ok = True
    elif (not tool_ok) and ln.strip() == 'if name == "web_search":':
        ind = ln[:len(ln) - len(ln.lstrip())]
        out.append(ind + 'if name == "run_shell":')
        out.append(ind + '    return run_shell_command(arguments.get("command", ""))')
        out.append(ln)
        tool_ok = True
    elif (not def_ok) and ln.startswith("def run_tool(name, arguments):"):
        for piece in RUN_SHELL_DEF.split(chr(10)):
            out.append(piece)
        out.append("")
        out.append(ln)
        def_ok = True
    else:
        out.append(ln)
    i += 1

missing = []
if not allow_ok:
    missing.append("allowlist")
if not args_ok:
    missing.append("menu")
if not tool_ok:
    missing.append("runner")
if not def_ok:
    missing.append("def")
if missing:
    print("anchors missing: " + ", ".join(missing) + " - nothing changed")
    raise SystemExit

bak = agent + ".bak_shell"
shutil.copy2(agent, bak)
open(agent, "w", encoding="utf-8").write(chr(10).join(out) + chr(10))
try:
    py_compile.compile(agent, doraise=True)
    print("patch ok: run_shell is live")
    print("backup: agent.py.bak_shell | log: shell_log.txt")
except Exception as e:
    shutil.copy2(bak, agent)
    print("compile check failed, agent.py restored: " + str(e))
