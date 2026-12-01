#!/usr/bin/env node
// Checks every skill in skills/: SKILL.md frontmatter (name = folder, description present),
// README.md and CHANGELOG.md present, and listed in .claude-plugin/marketplace.json.
import { readdirSync, readFileSync, existsSync } from "node:fs";
import { join } from "node:path";

const root = new URL("..", import.meta.url).pathname;
const skillsDir = join(root, "skills");
const marketplace = JSON.parse(readFileSync(join(root, ".claude-plugin/marketplace.json"), "utf8"));
// Each plugin installs one skill: its source is the skill folder itself.
const listed = new Set(marketplace.plugins.map((p) => String(p.source).replace(/^\.\//, "")));

const errors = [];
const skills = readdirSync(skillsDir, { withFileTypes: true }).filter((d) => d.isDirectory());

for (const { name } of skills) {
  const dir = join(skillsDir, name);
  const fail = (msg) => errors.push(`${name}: ${msg}`);

  if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(name)) fail("folder name must be lowercase with dashes");
  for (const file of ["SKILL.md", "README.md", "CHANGELOG.md"])
    if (!existsSync(join(dir, file))) fail(`missing ${file}`);
  if (!listed.has(`skills/${name}`)) fail(`no plugin with source "./skills/${name}" in .claude-plugin/marketplace.json`);
  if (!existsSync(join(dir, "SKILL.md"))) continue;

  const frontmatter = readFileSync(join(dir, "SKILL.md"), "utf8").match(/^---\n([\s\S]*?)\n---/);
  if (!frontmatter) {
    fail("SKILL.md has no frontmatter");
    continue;
  }
  const field = (key) => frontmatter[1].match(new RegExp(`^${key}:\\s*(.+)$`, "m"))?.[1].trim();
  if (field("name") !== name) fail(`frontmatter name "${field("name")}" must equal the folder name`);
  const description = field("description");
  if (!description) fail("frontmatter description is missing");
  else if (description.length > 1024) fail("description is longer than 1024 characters");
}

if (errors.length) {
  console.error(errors.join("\n"));
  process.exit(1);
}
console.log(`OK: ${skills.length} skill(s) valid`);
