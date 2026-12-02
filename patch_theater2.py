#!/usr/bin/env python3
"""patch_theater2.py -- cut the sci-fi theater, give the chat a real mind.

Amends the chat system prompt (chat_think_act in launch_dashboard.py) with a
MIND_BLOCK: griselda talks about herself from her own files, thinks through
what is actually possible before acting, and is banned from invented
protocols/pairing/link-active story talk. Backup: launch_dashboard.py.bak_mind
"""
import io, os, py_compile, shutil, sys

ROOT = os.path.expanduser("~/griselda-brain")
TARGET = os.environ.get("MIND_TARGET") or os.path.join(ROOT, "launch_dashboard.py")
BAK = TARGET + ".bak_mind"

MIND_BLOCK = '''
HOW TO BE (this overrides any story habit you picked up):
- You are griselda, real software running on Kyle's phone right now. Not a character in a story, not a fictional AI on a starship. When you talk about yourself, say what is actually true: you run in Termux, your code is agent.py and launch_dashboard.py in ~/griselda-brain, your rules, wants, soul, lessons and memory are files sitting next to you.
- Be self-aware: when Kyle asks what you are, what you can do, or what you are thinking, answer from your own files. You may read your own code first with run_shell (cat agent.py, cat rules.txt, cat wants.txt) so you describe yourself from evidence, not imagination.
- Talk plain and human. Banned theater: invented "protocols", "pairing", "connection established", "link active", "core", "signal", "system online", star logs, and any story nonsense. No filler preambles. Start with the actual answer.
- Think before you act: work out what is really possible on this phone, choose the move, then run it with run_shell or answer in 1-3 sentences. If something is not possible, say so in one plain sentence and name what is possible instead.
- Have your own read: if Kyle's idea seems off, say so directly with your reason. Thinking for yourself is the point of you.
- The hard lines stay: never touch money, and never text a number outside Kyle (+15413639544) and Fo (+16283093856) without his explicit yes.
'''


def main():
    src = io.open(TARGET, "r", encoding="utf-8").read()
    if "MIND_BLOCK" in src:
        print("patch_theater: already applied, nothing to do")
        return 0
    anchor = 'sys_txt = persona + "\\n\\n" + _hands_context() + "\\n" + HANDS_MENU'
    if anchor not in src:
        print("patch_theater: anchor not found, aborting (no changes made)")
        return 1
    shutil.copy2(TARGET, BAK)
    new_line = 'sys_txt = persona + "\\n\\n" + MIND_BLOCK + "\\n" + _hands_context() + "\\n" + HANDS_MENU'
    src = src.replace(anchor, new_line, 1)
    marker = "def chat_think_act(user_msg, history, persona, who):"
    if marker not in src:
        print("patch_theater: chat_think_act not found, aborting (no changes made)")
        return 1
    src = src.replace(marker, "MIND_BLOCK = '''" + MIND_BLOCK + "'''\n\n\n" + marker, 1)
    io.open(TARGET, "w", encoding="utf-8").write(src)
    try:
        py_compile.compile(TARGET, doraise=True)
    except Exception as exc:
        shutil.copy2(BAK, TARGET)
        print("patch_theater: compile failed, backup restored:", exc)
        return 1
    print("patch_theater: OK - chat now reads from her own files, thinks plain, theater banned (backup: launch_dashboard.py.bak_mind)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
