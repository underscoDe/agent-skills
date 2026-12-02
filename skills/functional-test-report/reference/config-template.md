# <name> project config for functional-test-report

Copy it either to `.claude/functional-test-report.md` at the root of the tested repository (shared with the team), or to `functional-test-report/<repo-name>.md` in the Claude Code config directory (`$CLAUDE_CONFIG_DIR` or `~/.claude`, private config). Never put a password, token or secret in it.

## Project
- Name: <name>
- Integration branch for the diff: <origin/develop | origin/main>

## Front end
- Launch configuration (`.claude/launch.json`): `<name>`
- Local URL: `<http://localhost:3000>`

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

## DOM landmarks (optional)
- <Element to outline on an upload during a video (`rowSelector` in the `upload` snippet), labels to wait for after loading…>

## User preferences (optional)
- <Constraints on test data, personal rules about browser use…>

## Project recipes (optional)
<Business snippets: list test data by state, calls that need special parameters… Same rule as the generic snippets: never return the token.>
