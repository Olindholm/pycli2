# Instructions for AI agents

- Read `README.md` and `CONTRIBUTING.md` first, and follow them. Update them when a change makes
  them outdated.
- Never read `.env`, `*.key` or `*.pem` files, with any tool or command. Never print secrets.
- Run all checks in `CONTRIBUTING.md` before saying that a change is done. Use `git add` on new
  files first, since the checks only cover files that Git tracks.
- Never skip the checks with `--no-verify`.

## Agent skills

### Issue tracker

Issues are tracked in GitHub Issues on `Olindholm/pycli2`. See `docs/agents/issue-tracker.md`.

### Triage labels

The five default triage labels, each named after its role. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.
