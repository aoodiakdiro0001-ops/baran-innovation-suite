---
name: hygiene-fixture
name: hygiene-fixture-repeat
description: Use when a task needs the fixture that verifies audit-skill detects broken frontmatter.
mode: subagent
model: example/free-model
temperature: 0.1
tools:
  bash: false
  write: true
---

# Hygiene fixture (used only by `audit-skill selftest`)

Body text with no hostile content.
