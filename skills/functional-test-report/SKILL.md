---
name: functional-test-report
description: Runs a ticket's end-to-end functional tests on a web app in Claude Code's built-in browser, checks results against the API, then writes a condensed test report with screenshots and videos, ready to paste into a GitLab, GitHub or other ticket. Use when the user asks for a test report, a functional test report, QA evidence or end-of-ticket proof (also "rapport de tests", "rapport de test fonctionnel", "recette").
argument-hint: "[pasted ticket or number]"
---

# Functional test report

This skill tests a ticket itself in the built-in browser, then writes the report. It is generic: everything specific to a project (URLs, API, accounts, business statuses, recipes) comes from a project config file, and everything specific to the machine (operating system, screen recorder, local repository or not) is found out at run time. When a step below does not fit the situation, adapt it and say how, rather than skipping it or stopping.

## Project config

At startup, load the config of the project under test, in this order:
1. a config file the user attached to the conversation or named by its path (for example one shared by a colleague);
2. `.claude/functional-test-report.md` at the root of the tested repository;
3. `functional-test-report/<project>.md` in the user's Claude Code config directory (`$CLAUDE_CONFIG_DIR`, or `~/.claude` if it is not set). `<project>` is the repository name, or, without a local repository, the project name the user gives.

If none exists, build one with the user (below) and test nothing until they confirm it. Never guess a URL, an endpoint, an account or a business rule.

### Without a config
1. Ask the user for the front-end URL to test (local or deployed) and whether a config already exists somewhere, for example with a colleague.
2. Otherwise, open that URL, check that a user is signed in, open a page that loads data, then run the `discover` snippet. It returns candidates only: the API bases the page called, the names (never the values) of storage keys that look like a token, and the schema URLs that answered with OpenAPI.
3. Fill `reference/config-template.md` with these candidates, each marked "(discovered, to confirm)". Leave roles, accounts and business rules empty: only the user knows them.
4. Show the draft, ask the user to confirm or correct it, and ask where to save it: location 3 by default, location 2 to share it with the team. Then start the steps.

Below, "the config" means this file. Its project-specific instructions (recipes, DOM landmarks, user preferences, report language) take precedence over this skill's defaults.

## Report language

Write the report in the language set in the config (`Report language`). If none is set, use the language the user writes in. The fixed wording of the template (verdicts, section titles, "Evidence:") is translated into that language, or taken from the config if it gives it.

## Hard rules

- Never type a password. If the login screen appears, or a role change is needed, ask the user to sign in in the pane, then wait.
- The auth token read in the page is only used by `fetch` calls run from the page. Never return, display, copy or write it. The snippets in `reference/snippets.md` only return the useful fields.
- Never read, display or copy the contents of a `.env` file or any secret.
- Reads (`GET`, OpenAPI schema) need no approval. Any action that changes data needs the user's yes right before it, naming the action and its effect ("Submit `<record>`: its status will change and it can no longer be used for this test."). This covers a save, a submission, sending a comment, deleting or replacing a file, and any `POST`/`PATCH`/`PUT`/`DELETE` run by hand, even one expected to fail (for example an expected `409`).
- Never put data back into an earlier state or create data without approval. If no test data is in the required state, stop and say so.
- A tool limitation is not a product defect. Examples: the system file picker, a `blob:` tab that does not display, requests to an API on another domain missing from the network tab, the simulated cursor in videos.
- Report what was actually observed. A scenario that was not run is "not tested", never "passed".
- A scenario flagged for video at approval is not finished without its video. Never drop the recording to save a round trip with the user: ask them to start it. If the video could not be made, the scenario keeps its verdict and the report says so in one sentence ("Video not recorded: <reason>.").
- Use realistic test data, following the preferences in the config.

## Steps

### 1. Prerequisites
- Ticket: it must be pasted in the conversation. Otherwise, ask for it. Never guess its number.
- Where to test: a local front end (launch configuration in the config) or a deployed one (deployed URL in the config, or given by the user). If the config gives both, ask which one, unless the ticket settles it.
- With a local repository of the tested app:
  - Git context: branch (`git branch --show-current`), commit (`git rev-parse --short HEAD`), uncommitted local changes (`git status --short`). This context is for internal use only (final summary): it does not appear in the report.
  - Ticket diff: `git diff <integration branch from the config>...HEAD --stat`, plus the working tree diff. If `git fetch` fails silently (for example SSH blocked in the sandbox), tell the user instead of comparing against a stale base.
- Without a local repository: skip the git context and the diff. Scenarios then come from the ticket alone: say so when proposing them, and ask for the merge request or the changed screens if the ticket is too vague. Before testing, check that the ticket's change is deployed (a visible change, a field in the schema). If it is not, stop and say so.
- Open the front end: `preview_start` with the name of its launch configuration for a local one (this is not a build), `navigate` to its URL for a deployed one. Check that no login page is shown and note the signed-in role.
- Operating system: `uname -s` (`Linux`, `Darwin` for macOS…), and on Linux the desktop (`echo $XDG_CURRENT_DESKTOP`). It decides the screen recorder for videos (see "Screen recorders"). If the shell does not run on the machine that shows the browser (for example a cloud session linked to the user's computer), ask the user for their system instead.
- Pane size: keep the pane's own size and do not use `resize_window`. A forced size still yields screenshots as wide as the pane, with smaller text.

### 2. Propose the scenarios, then wait for approval
From the ticket and the diff (or the ticket alone), propose a short list. For each scenario, give:
- the goal and the role;
- the required data state, and whether the scenario uses up a record;
- the steps and the expected result;
- the actions that change data;
- whether it deserves a video (multi-step flow).

Only the user can switch accounts: order the scenarios to group them by role, and say how many switches the run needs.

Before the user answers, only the reads that help write the proposal are allowed (schema, list of available data). Running a scenario, even one that changes nothing, waits for approval.

### 3. Check the contract
If the config gives an OpenAPI schema, read it (`schema` snippet) and confirm that what the ticket depends on is deployed: fields, endpoints, response codes. The report has no dedicated section for this. A gap, including an outdated description, becomes a backend line under "Anomalies". A useful confirmation goes into the relevant scenario.

### 4. Pick the test data
List the data visible to the signed-in account, with its state: recipes from the config, or the `api` snippet with an endpoint found in the schema. Propose the data to use for each scenario. If a scenario uses up a record (submission, status change), say so, because later scenarios will need another one.

### 5. Run
For each scenario:
- Wait for loading: after a navigation or a reload, the page may first show skeletons, and an immediate inspection gives false negatives. Before any DOM check or screenshot, wait for an expected element to be present (`wait-dom` snippet).
- Waiting for backend processing (analysis, job queue): `javascript_tool` stops after 45 s and a foreground `sleep` is blocked in Bash. Use the `wait-status` snippet, which polls in batches of under 40 s, and run it again until the expected state is reached.
- Screenshots at key moments (initial state, action, result), with readable modals and error messages. Look at each screenshot before keeping it. If it shows a token or a personal email address, mask it (`convert in.jpg -fill black -draw "rectangle x0,y0 x1,y1" out.jpg`) or take it again.
- Each screenshot returned by the tool is a `.jpg` file whose path is given in the result (`[Image: source: …]`). Copy it right away to `evidence/<ticket>-<scenario>-<NN>-<step>.jpg`, for example `42-resubmission-03-comment-modal.jpg`. Kebab-case slugs without accents, `NN` on two digits.
- File upload: the built-in browser cannot open the system file picker. Use the `upload` snippet, which creates a `File` and puts it in the target `input[type=file]`. Find the input with `read_page` or `find`, or through the DOM landmarks in the config.
- Driving the page: target elements by `ref` (`find`, `read_page`) rather than by coordinates. Coordinates are useless after a page change, and the pane size changes on its own. In a text field, click by `ref`, type, then check the value or the character counter shown, because input can be doubled.
- Link that opens a `blob:` URL: do not click it as is, because the built-in browser triggers a save dialog on the user's side. Run the `blob-intercept` snippet first, click, read the recorded call, then reload the page to restore `window.open`.
- API check after each significant action, with the `api` snippet, keeping only the useful fields. `read_network_requests` does not see calls to an API hosted on a different domain from the front end: in that case, do not use it as evidence.
- Interface specifics: when the app behaves unlike what a script expects (a list that scrolls in an inner container, sections collapsed by default, a viewer that is not a dialog), adapt the script, then note the specific for the end of the run.
- Video, for the scenarios flagged at approval:
  - Before the first video, check that the session can read the folder where the recorder saves (see "Screen recorders"). If not, ask the user to add that folder to the session.
  - Before the flow, ask the user to start their screen recorder (area or Claude window), then to reply "go". End the turn.
  - Before the "go", inject the `cursor-overlay` snippet. Inject it again after each navigation or reload.
  - On "go", run the flow without needless pauses. Before each step, call `window.__caption('Step N: …')`, and leave about one second between two actions. At the end of the flow, call `window.__caption('')`.
  - For a still screenshot taken during a recorded flow, call `window.__overlay(false)` first, then `window.__overlay(true)`.
  - Then, in a single message, ask the user to stop the recording and, if the next step needs one, for approval to run it.
  - Take the most recent file in the recorder's folder, after checking its timestamp. An `.mp4` is copied to `evidence/<ticket>-<scenario>-video.mp4`; another format (for example `.mov` or `.webm`) is converted to it: `ffmpeg -i <recording> -vcodec libx264 -crf 23 -an -movflags +faststart evidence/<ticket>-<scenario>-video.mp4`. The original stays where it is.
- Optional video check: extract 2 or 3 frames (`ffmpeg -ss <seconds> -i video.mp4 -frames:v 1 -vf scale=960:-1 frame.jpg`, in the sandbox, not in `evidence/`). Look at them to check the cursor, the captions and that no sensitive data shows. `ffprobe` gives the duration.
- Log every data change as it happens: status change, file added or deleted.

#### Screen recorders
Use, in this order: the recorder given in the config (`Video recorder`), otherwise the one for the detected system below, otherwise ask the user which recorder they use and where it saves, then offer to add it to the config.
- GNOME (Linux): Ctrl+Shift+Alt+R, then the area or the window. Files in `~/Videos/Screencasts/`, named `Screencast From <date> <time>.mp4`.
- macOS: Cmd+Shift+5, "Record Selected Portion" or the window, then "Record". Stop with the button in the menu bar or Cmd+Ctrl+Esc. Files on the Desktop by default (the "Options" menu changes the folder), named `Screen Recording <date> at <time>.mov`.
- Any system with OBS Studio: the user starts and stops the recording in OBS. Files in the output folder set in OBS.

### 6. Write
Write `report.md` in the output folder from the config (`<folder>/<ticket>/`, never in the tested repository), in the condensed format of `reference/report-template.md`. If the config points to a reference report, read it for tone and length.

Writing rules:
- No filler: each sentence gives an observed fact, a verdict or a piece of evidence.
- Header limited to the role, the test account and the test data with its identifier and starting status. No date, environment, branch, commit or mention of local changes.
- Scenarios in two to four sentences, then the verdict, then "Evidence: `…`".
- An empty section is removed, except "Anomalies".
- No "tool limitations" section. A limitation only appears if it prevented a check: the scenario is then "Not tested", with the reason in one sentence.

Then summarize for the user: verdict per scenario, anomalies, data changed, git context (if any), report path and list of evidence files with their size (`ls -la evidence/`). If the run found what the config lacked (interface specifics, a recorder, a recipe, a corrected value), offer to add it to the config, showing the lines to add.

### 7. Offer delivery (optional)
At the end, offer without imposing:
- Compression, only if a video is heavy. Default setting, keeping the original: `ffmpeg -i <video>.mp4 -vcodec libx264 -crf 30 -an -vf scale='min(1280,iw)':-2 -movflags +faststart <video>-compressed.mp4`. It gave under 0.5 MB for an interface video of about 80 s.
- A version ready for a forge (GitLab, GitHub or other): the user uploads the evidence and pastes the resulting links here. The skill then produces a copy of the report (`report-<forge>.md`, for example `report-gitlab.md`), without changing its text, except for the evidence:
  - in each scenario, "Evidence: `…`." becomes "Evidence below.", followed by one paragraph per file, in the order they were cited;
  - the Markdown is kept exactly as the forge returned it (for example with GitLab's `{width=… height=…}` attributes). If only a URL is given, write `![<file name>](<link>)`, including for a video, which GitLab renders as a player;
  - a video cited as `<x>-video.mp4` matches the link of `<x>-video-compressed.mp4` when the compressed version was uploaded;
  - a file cited outside "Evidence" (for example under "Anomalies") keeps its name in backticks.

  Then check that every link provided was placed and that no cited file was left without a link. Announce the count ("24 provided, 24 placed, 0 missing"), naming any gaps.
