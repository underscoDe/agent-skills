# Agent Skills

[![Validate skills](https://github.com/underscoDe/agent-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/underscoDe/agent-skills/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A collection of [Agent Skills](https://docs.claude.com/en/docs/claude-code/skills) for
Claude Code and other coding agents that read `SKILL.md` files (Codex, Cursor, Gemini CLI…).

Each skill is a self-contained folder: instructions in `SKILL.md`, plus the scripts and
reference files the agent runs or reads. Skills are versioned independently and tested.

## Catalog

| Skill | What it does | Language | Version |
| --- | --- | --- | --- |
| [figma-svg-integration](skills/figma-svg-integration) | Turns a Figma page exported as SVG into code in your front-end project (React, Next.js, Vue, Astro, Angular…), pixel-close, then checks it against the mockup and across breakpoints. | English | 1.2.0 |
| [functional-test-report](skills/functional-test-report) | Runs a ticket's end-to-end functional tests in Claude Code's built-in browser, checks results against the API, then writes a condensed test report with screenshots and videos, ready to paste into a GitLab or GitHub ticket. Needs the Claude desktop app. | English | 1.1.0 |

## Install

### Claude Code (plugin marketplace)

```text
/plugin marketplace add underscoDe/agent-skills
/plugin install figma-svg-integration@agent-skills
/plugin install functional-test-report@agent-skills
```

Each skill is its own plugin, so you install only what you need. Update later with
`/plugin marketplace update agent-skills`.

### Any agent (skills CLI)

```bash
npx skills add underscoDe/agent-skills --skill figma-svg-integration
```

### Manual

Copy a folder from `skills/` into `~/.claude/skills/` (all your projects) or
`.claude/skills/` (one project).

```bash
git clone https://github.com/underscoDe/agent-skills.git
cp -r agent-skills/skills/figma-svg-integration ~/.claude/skills/
```

## Requirements

Each skill lists its own requirements in its README. Skills here avoid npm and pip
dependencies and rely on common system tools instead.

## Repository layout

```text
skills/<skill-name>/
  SKILL.md        instructions and metadata (name, description) read by the agent
  README.md       human documentation: what, requirements, usage, limits
  CHANGELOG.md    version history
  scripts/        executable helpers the skill runs
  reference/      extra docs the agent loads on demand
template/         starting point for a new skill
.claude-plugin/   marketplace manifest for Claude Code
```

## Contributing

Issues and pull requests are welcome: bug reports, fixes, or a stack the skill handles
badly. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
