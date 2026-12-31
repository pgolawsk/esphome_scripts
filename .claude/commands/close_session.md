---
description: Close a FLUX session - check for open work, stop background tasks (also on devices), reply to Larry, commit and push, suggest a session name. Use when Pawelo or Larry asks to close the session.
---
# Close Session

Run this at the end of every FLUX session — also when Larry sends `/close_session` into a `larry-flux` tmux session (PKA SOP006 §7a).

Closing means nothing still needs work, not just ending the session (Pawelo, 2026-12-06, PKA SOP006 §4a).

1. **Check open work first, then decide.** List background tasks, watches, pending tests, and follow-ups waiting on Pawelo or on a device. Anything still useful or unfinished: **don't kill it and don't close**. Tell Pawelo what is open and what it waits for, and ask whether to keep the session open, let it finish, or stop it. Only when everything is finished (or Pawelo says stop) → next step.
2. **Stop background work** before calling anything closed: every background task this session started (`TaskStop`), **plus the remote remainder on each device used** — stopping a local `ssh` does not kill the remote pipeline. Typical FLUX background work: `esphome logs`, OTA uploads, serial monitors, `ssh` to routers. Find a remote remainder with `grep -l '<pattern>' /proc/[0-9]*/cmdline` (pattern in a character class, e.g. `c8:0a:3[5]`, so it doesn't match the search itself), kill the shell PID and its children, and check that `/proc/<pid>` is gone. Report "background: none left" (or what was stopped) in the debrief.
3. Follow `.claude/agents/flux.md` § **Session closing** (summary, `LARRY_DONE_*` reply + delete the consumed `FLUX_TASK_*`, BACKLOG status, `version:` reminder).
4. `git status` — uncommitted changes of this session: run ECHO if its triggers apply, then commit and push them without asking; list the hashes in the `LARRY_DONE_*` reply.
5. Follow § **Suggest session rename**.

If nothing was done this session, say so briefly.
