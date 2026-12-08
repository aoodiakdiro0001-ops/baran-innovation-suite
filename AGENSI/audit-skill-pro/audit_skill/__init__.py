"""audit-skill-pro — read-only auditor for AI skill/agent files.

Pro edition: every rule from the free edition plus the expanded attack
surface (SEC016-SEC021), SARIF/HTML reports, baseline diffing, and
custom team rules. Still read-only: scanning never writes or executes.
"""
__version__ = "2.0.0"
EDITION = "pro"

from .scanner import Report, scan  # noqa: F401
from .rules import Finding, all_rules  # noqa: F401

__all__ = ["__version__", "EDITION", "scan", "Report", "Finding", "all_rules"]
