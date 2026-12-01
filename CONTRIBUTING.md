# Contributing

## Reporting a problem

Open an issue with the skill name, your agent (Claude Code, Codex…), your stack, what you
asked and what happened. For `figma-svg-integration`, the output of
`bash scripts/check-env.sh` and `bash scripts/selftest.sh` helps a lot.

## Changing a skill

1. Keep the change focused on one skill.
2. Run its self-test if it has one, and `node scripts/validate.mjs` at the repo root.
3. Add an entry to the skill's `CHANGELOG.md` and bump its version in
   `.claude-plugin/marketplace.json` and in the catalog table of the root `README.md`.

## Adding a skill

1. Copy `template/` to `skills/<skill-name>/` (lowercase, dashes).
2. Fill in `SKILL.md`: `name` must equal the folder name; `description` says what the
   skill does **and when to use it** — that is what the agent reads to decide to load it.
3. Write `README.md` and `CHANGELOG.md`.
4. Add a plugin to `.claude-plugin/marketplace.json` with `"source": "./skills/<skill-name>"`,
   `"strict": false` and `"skills": ["./"]` (copy the existing entry), so installing it brings
   only this skill. Add the skill to the catalog in `README.md`.
5. Run `node scripts/validate.mjs`.

## Releases

Each skill is released with a tag of the form `<skill-name>-v<version>`
(for example `figma-svg-integration-v1.1.0`) and a GitHub release that attaches a zip of
the skill folder.
