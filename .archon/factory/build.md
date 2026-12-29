# Build policy

Follow `AGENTS.md`, `CLAUDE.md` and `.claude/rules/`. These points settle them for the factory only.

- The factory made the worktree and branch for the item. Work there. The project's skills are not here: where
  `AGENTS.md`, `CLAUDE.md` or a rule names one, do the work without it. Do not run `setup-worktree.sh` and do not
  create another worktree or branch. There is no `.env` and no local `configs/`, and nothing here needs them.
- The owner's order to the factory is the explicit instruction to open one pull request for that item. Closing a pull
  request and merging still follow the project's rules and the land stage.
- Update `VERSION`, the README badge, `docs/user/version.json` and `docs/user/releases.md` together, and the other
  docs the change affects, as `AGENTS.md` and `CLAUDE.md` describe.
- Never touch production, run Terraform or Ansible, or connect to a live host. Never start, stop or restart the
  development server or its processes, or Docker. When an item needs any of that, leave it to the owner and say so.
- Run only the tests that cover the change. Backend: `.archon/factory/check.sh backend tests/test_<name>.py`, which
  also sets up Python. Frontend: `pnpm install --frozen-lockfile` in `frontend-react`, then
  `pnpm exec vitest run <file>` and `pnpm lint`. The land stage runs the whole suites.
- Say in the pull request what was done, how it was tested and what is left, and what only the owner can judge, such
  as how a UI change looks.
