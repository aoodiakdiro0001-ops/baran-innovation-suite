"""audit-skill — read-only auditor for AI skill/agent files (free edition).

Free edition: 26 core rules covering prompt-injection patterns, leaked
credentials, dangerous shell commands, and frontmatter hygiene. Still
read-only: scanning never writes or executes.

The Pro edition adds SEC016-SEC021 (expanded attack surface), SARIF/HTML
reports, baseline diffing, and custom team rules.
"""
__version__ = "1.0.0"
EDITION = "basic"

from .scanner import Report, scan  # noqa: F401
from .rules import Finding, all_rules  # noqa: F401

__all__ = ["__version__", "EDITION", "scan", "Report", "Finding", "all_rules"]
