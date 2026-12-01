# Close Session

Run this at the end of every FLUX session — also when Larry sends `/close_session` into a `larry-flux` tmux session (PKA SOP006 §7a).

1. Follow `.claude/agents/flux.md` § **Session closing** (summary, `LARRY_DONE_*` reply + delete the consumed `FLUX_TASK_*`, BACKLOG status, `version:` reminder).
2. `git status` — uncommitted changes of this session: run ECHO if its triggers apply, then commit and push them without asking; list the hashes in the `LARRY_DONE_*` reply.
3. Follow § **Suggest session rename**.

If nothing was done this session, say so briefly.
