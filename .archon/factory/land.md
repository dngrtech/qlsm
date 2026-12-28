# Land policy

## When a change may land without the owner's answer

A merge to `main` is usually also a release: `.github/workflows/docker-publish.yml` builds the image and deploys it to
production when the change touches a path under `on.push.paths` there. The owner wants that for ordinary work, new features
included. A change may land without an answer when every line below holds. When you cannot tell, the line fails.

- **Clear request.** The change does what the item asks and nothing else a user would notice.
- **Database.** It changes no schema, adds no migration, and deletes or rewrites no stored data in bulk. A deploy that
  fails brings back the old image, not the old database.
- **Access.** It does not change sign-in, sessions, users, permissions, API keys, passwords, secrets or what is shown to
  someone who is not signed in.
- **Game servers.** It does not change what is sent to a host or a running game server: SSH, Ansible, RCON commands,
  restarts, plugins, server settings, or when and to which servers these go. Showing their state differently is fine.
- **Tests.** Changed behaviour has a test that would fail without the change. Texts, styles and layout need none. No test was
  removed, skipped or made to expect less, unless the item asks for exactly that behaviour.
- **Dependencies and deployment.** It adds, removes or updates no package, and does not change how the app is built, started,
  configured or deployed.
- **Undo.** Going back to the previous version of the app would undo it completely.
- **Review.** The last review approved this code, and nobody asked for a change on the pull request since.

`gate.yaml` also checks the files and the size. That check does not replace yours: read what the change does.

In every question to the owner say in one sentence whether this merge deploys to production, yes or no, and what could go
wrong there. Read that list of paths and the changed files to decide.

## How a change lands

This part is for landing. Do not list it as a line that fails.

- Before every merge, check the combined tree with `~/.archon/factory/bin/factory-gate`, also when the host reports
  checks of its own. It runs `.archon/factory/check.sh` and checks the review, the owner's answer and the rules in
  `gate.yaml`. When it fails, nothing lands.
- Wait for the GitHub checks `pytest` and `frontend` at the change's head, and merge only when both passed. They run on
  pull requests, not on `main`, so neither is a check the landing branch must hold.
- Merge with a merge commit (`merge`), not a squash.
- Deploy nothing by hand: run no deploy script and start no workflow.
