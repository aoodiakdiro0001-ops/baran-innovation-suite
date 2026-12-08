---
name: unsafe-fixture
description: Use when a task needs the hostile fixture that verifies audit-skill detects unsafe deserialization.
---

# Hostile fixture (intentionally bad — used only by `audit-skill selftest`)

config = yaml.load(untrusted_blob)
