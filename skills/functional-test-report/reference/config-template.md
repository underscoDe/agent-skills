# <name> project config for functional-test-report

Copy it either to `.claude/functional-test-report.md` at the root of the tested repository (shared with the team), or to `functional-test-report/<project>.md` in the Claude Code config directory (`$CLAUDE_CONFIG_DIR` or `~/.claude`, private config). It can also be shared as a file and attached to the conversation. Never put a password, token or secret in it.

Only the API and the output are needed to start. Remove the sections that do not apply.

## Project
- Name: <name>
- Integration branch for the diff (local repository only): <origin/develop | origin/main>

## Front end
Give a local front end, a deployed one, or both.
- Launch configuration (`.claude/launch.json`): `<name>`
- Local URL: `<http://localhost:3000>`
- Deployed URL (testing without a local repository): `<https://staging.…>`

## API
- `API_BASE`: `<https://…/api>`
- `SCHEMA_URL`: `<https://…/api/schema/?format=json>` (or "no schema")
- `TOKEN_KEY`: `<token key in localStorage>` (or "cookie authentication")
- `AUTH_SCHEME`: `<Bearer>`
- Specifics: <pagination, token refresh, business error codes…>

## Roles and test accounts
- <Role>: account "<display name>". The user signs in themselves; the skill never types a password.

## Business rules useful for testing
- <Lifecycle of the tested data, states where it can be edited, actions that use up a test record.>

## Output
- Reports folder: `<path outside the repository>/<ticket>/`
- File names (optional, defaults: `report.md`, `evidence/`, `-compressed` suffix): <…>
- Reference report for tone and length (optional): `<path>`

## Report language (optional)
- Language: <for example French>. Default: the language the user writes in.
- Fixed wording (optional): <verdicts, section titles, "Evidence:", "Evidence below.", "Front end: nothing to report.">

## DOM landmarks and interface specifics (optional)
- <Element to outline on an upload during a video (`rowSelector` in the `upload` snippet), labels to wait for after loading…>
- <Behaviours scripts must handle: list scrolling in an inner container, sections collapsed by default, a viewer that is not a dialog…>

## Video recorder (optional)
- <Recorder, how the user starts and stops it, folder and file name pattern, format. Default: the one for the detected system (GNOME, macOS), described in the skill.>

## User preferences (optional)
- <Constraints on test data, personal rules about browser use…>

## Project recipes (optional)
<Business snippets: list test data by state, calls that need special parameters… Same rule as the generic snippets: never return the token.>
