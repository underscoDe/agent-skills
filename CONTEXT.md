# Context

## Status as of 2026-12-02

- `functional-test-report` 1.0.0 is released: commit `d6c20ff` on `main`, tag
  `functional-test-report-v1.0.0`, GitHub release with the skill zip. The "Validate skills"
  CI passes.
- `functional-test-report` 1.1.0 (English translation, configurable report language) is
  released: commit `6017d0d`, tag `functional-test-report-v1.1.0`, GitHub release with the
  skill zip. The CI passes.
- `figma-svg-integration` 1.2.0 (English translation, including script outputs) is released:
  tag `figma-svg-integration-v1.2.0`, GitHub release with the skill zip. The catalog version in
  `.claude-plugin/marketplace.json` is now 1.2.0.

## Decisions

- `functional-test-report` stays generic. Everything project-specific (API, test accounts,
  business statuses, recipes) lives in a per-project config, looked up in
  `.claude/functional-test-report.md` of the tested repository, then in
  `functional-test-report/<repo>.md` of the Claude Code config directory. No internal data
  from an employer or client goes into this repository.
- Everything in this repository is in English, including skill content and script outputs.
  `functional-test-report` sets its report language per project.
- Report format: condensed. The header only gives the role, the test account and the test
  data with its starting status. Scenarios take two to four sentences. There is no "tool
  limitations" section. The "Anomalies" section is always present.
- Uploading to a forge and compressing videos are optional, offered at the end of the run.
- The skill needs the Claude desktop app (built-in browser), so it is not offered through
  `npx skills add`.
- Videos: the system screen recorder, started by the user, with a cursor simulated in the
  page (`cursor-overlay`). Tested with GNOME on Wayland.

## To do

- Run the per-project config lookup on a real ticket (not tested since the split).
- Test on a second project that is not a React app with a REST API.
- Keep a single source for the skill: a manually installed copy currently coexists with the
  one in this repository. Install the plugin from the marketplace and remove the manual copy.
- Optional: an evidence-upload snippet for GitHub, like the existing one for GitLab in a
  private config.
