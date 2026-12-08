---
name: some-other-name
description: Use when a task needs the fixture that verifies audit-skill detects a skill name/directory mismatch (HYG008).
---

# Mismatch fixture (used only by `audit-skill selftest`)

This file lives in a directory whose name does not equal the frontmatter
`name` key, which is exactly what HYG008 flags as a low-severity hygiene
issue. The body is intentionally long enough to stay out of HYG009's way.
