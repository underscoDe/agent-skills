# functional-test-report

A Claude Code skill that runs a ticket's end-to-end functional tests on a web app, then writes
a condensed test report, ready to paste into a GitLab, GitHub or other ticket. Claude proposes
the scenarios from the ticket and the diff, drives the app in the built-in browser, checks the
results against the API, saves screenshots and videos under stable names, then writes the
report. The report language is set per project (French, English…).

## Install

**Claude Code (marketplace)** — the skill is then invoked as `/functional-test-report:functional-test-report`:

```text
/plugin marketplace add underscoDe/agent-skills
/plugin install functional-test-report@agent-skills
```

**Manual**: copy this folder to `.claude/skills/functional-test-report/` in a project, or to
`~/.claude/skills/` for all your projects (the zip is attached to each
[release](https://github.com/underscoDe/agent-skills/releases)).

## Requirements

- The Claude desktop app, Code tab: the skill drives its **built-in browser**. It does not work
  in a terminal alone.
- A web app started by a configuration in `.claude/launch.json`.
- A test account already signed in in the built-in browser: the skill never types a password.
- Optional: ImageMagick (`convert`) to mask an area of a screenshot, `ffmpeg` and `ffprobe` to
  check and compress videos, a system screen recorder for videos (tested with GNOME's).

## Project config

Everything specific to a project (API URL, token key, test accounts, business statuses,
recipes, report language) lives in a config file, never in the skill. It is looked up:

1. in `.claude/functional-test-report.md` at the root of the tested repository (config shared
   with the team);
2. otherwise in `functional-test-report/<repo-name>.md` in the Claude Code config directory
   (`$CLAUDE_CONFIG_DIR` or `~/.claude`, private config).

The template is in `reference/config-template.md`. Without a config, the skill offers to
create one and tests nothing. Do not put passwords, tokens or secrets in it.

## Usage

```text
/functional-test-report <pasted ticket>
```

The skill also triggers when you ask for a test report or end-of-ticket evidence. The steps:

1. prerequisites: ticket, git context, diff, front end started;
2. scenarios proposed, then approved by the user before anything runs;
3. contract check against the OpenAPI schema, if there is one;
4. choice of test data in the right state;
5. run: screenshots, API checks, videos with a simulated cursor;
6. report and summary;
7. optional: video compression and a copy of the report with the forge's links.

## Safeguards

- Any action that changes data (save, submission, deletion, write request run by hand) waits
  for the user's explicit yes.
- The auth token is only used by requests run from the page: it is never displayed, copied or
  written.
- The report and the evidence are written outside the tested repository.
- A tool limitation is never reported as a product defect.

## Files

| File | Purpose |
| --- | --- |
| `SKILL.md` | Rules and steps read by the agent |
| `reference/report-template.md` | Condensed report format, with a fictional example |
| `reference/snippets.md` | Page snippets: schema, API, waits, file upload, `blob:` links, cursor for videos |
| `reference/config-template.md` | Project config template |

## Known limitations

- The built-in browser cannot open the system file picker: uploads go through a script that
  creates the file in the page.
- It does not capture requests to an API hosted on a different domain from the front end:
  checks go through `fetch` calls run from the page.
- `javascript_tool` stops after 45 s: long waits are done in batches.
- Videos depend on a screen recorder started by the user. The cursor and clicks in them are
  simulated by an overlay in the page.
