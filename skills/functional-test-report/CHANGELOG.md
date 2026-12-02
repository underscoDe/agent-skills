# Changelog

## 1.1.0 — 2026-12-02

### Changed

- The skill, its references, README and changelog are now in English.
- The report language is set per project (`Report language` in the config), defaulting to
  the language the user writes in. The fixed wording of the template is translated into it.
- Default output names are now in English: `report.md`, `evidence/`, `-compressed` suffix for
  compressed videos. The config can override them.

## 1.0.0 — 2026-12-02

### Added

- First public release, born from two real test campaigns on a React web app with a REST API.
- `SKILL.md`: seven steps (prerequisites, scenarios approved before running, OpenAPI contract,
  data choice, run, writing, optional delivery) and safeguards (no password, token never
  exposed, approval before any write).
- Per-project config, looked up in the tested repository, then in the Claude Code config
  directory, with the `reference/config-template.md` template.
- `reference/report-template.md`: condensed report (header limited to role, account and test
  data, scenarios in two to four sentences, anomalies by origin and severity, data changed).
- `reference/snippets.md`: `schema`, `api`, `wait-dom`, `wait-status`, `blob-intercept`,
  `cursor-overlay` (cursor, clicks and captions visible in videos) and `upload` (valid
  minimal PDF or text).
- Optional delivery: video compression with `ffmpeg` and a copy of the report with the links
  returned by the forge, with a count of placed links.
