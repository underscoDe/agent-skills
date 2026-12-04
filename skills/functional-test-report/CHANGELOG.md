# Changelog

## 1.2.0 — 2026-12-04

From the feedback of a first run by another user, on a deployed environment, from macOS,
without the tested repository.

### Added

- Testing a deployed environment without a local repository: the git context and the diff
  are skipped, scenarios come from the ticket, and the skill first checks that the change is
  deployed. The config takes a deployed URL.
- Building a missing config: the new `discover` snippet lists the API bases called by the
  page, the names of token-like storage keys and the OpenAPI schema URLs. The draft is
  confirmed by the user before any test.
- Config passed as a file attached to the conversation, looked up first.
- Screen recorders chosen per machine: config first, then the detected system (GNOME,
  macOS), otherwise asked. Recordings in another format (`.mov`, `.webm`) are converted to
  `.mp4`. The session must be able to read the recorder's folder.
- Rule: a scenario flagged for video is not finished without its video. A missing video is
  stated in the report.
- At the end of a run, an offer to add to the config what it lacked (interface specifics,
  recorder, recipes).

### Changed

- Before approval, only the reads that help write the proposal are allowed. Running a
  scenario, even read-only, waits for approval.
- Scenarios are grouped by role, with the number of account switches the run needs.
- The config template has sections for interface specifics and the video recorder.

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
