import json
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AnalysisFinding:
    """Represents a problem or observation found during agent analysis."""

    category: str
    severity: str
    message: str
    recommendation: str
    trace_id: str | None = None
    details: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if not isinstance(self.category, str) or not self.category.strip():
            raise ValueError("category must be a non-empty string.")

        if self.severity not in {"info", "warning", "critical"}:
            raise ValueError(
                "severity must be 'info', 'warning', or 'critical'."
            )

        if not isinstance(self.message, str) or not self.message.strip():
            raise ValueError("message must be a non-empty string.")

        if (
            not isinstance(self.recommendation, str)
            or not self.recommendation.strip()
        ):
            raise ValueError("recommendation must be a non-empty string.")

        if self.trace_id is not None and (
            not isinstance(self.trace_id, str) or not self.trace_id.strip()
        ):
            raise ValueError("trace_id must be a non-empty string or None.")

        if not isinstance(self.details, dict):
            raise TypeError("details must be a dictionary.")

    def to_dict(self) -> dict:
        return {
            "category": self.category,
            "severity": self.severity,
            "message": self.message,
            "recommendation": self.recommendation,
            "trace_id": self.trace_id,
            "details": self.details,
        }


@dataclass
class AnalysisReport:
    """Stores findings produced by automatic agent analysis."""

    findings: list[AnalysisFinding] = field(default_factory=list)

    def __post_init__(self):
        if not isinstance(self.findings, list):
            raise TypeError("findings must be a list.")

        if not all(
            isinstance(finding, AnalysisFinding)
            for finding in self.findings
        ):
            raise TypeError(
                "All findings must be AnalysisFinding instances."
            )

    @property
    def total_findings(self) -> int:
        return len(self.findings)

    @property
    def critical_count(self) -> int:
        return sum(
            finding.severity == "critical"
            for finding in self.findings
        )

    @property
    def warning_count(self) -> int:
        return sum(
            finding.severity == "warning"
            for finding in self.findings
        )

    @property
    def info_count(self) -> int:
        return sum(
            finding.severity == "info"
            for finding in self.findings
        )

    def add_finding(self, finding: AnalysisFinding) -> None:
        if not isinstance(finding, AnalysisFinding):
            raise TypeError("finding must be an AnalysisFinding instance.")

        self.findings.append(finding)

    def to_dict(self) -> dict:
        return {
            "total_findings": self.total_findings,
            "critical_count": self.critical_count,
            "warning_count": self.warning_count,
            "info_count": self.info_count,
            "findings": [
                finding.to_dict()
                for finding in self.findings
            ],
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)


    def to_markdown(self) -> str:
        """Convert the analysis report into a readable Markdown report."""

        lines = [
            "# AgentTest Analysis Report",
            "",
            "## Summary",
            "",
            f"- Total findings: {self.total_findings}",
            f"- Critical: {self.critical_count}",
            f"- Warnings: {self.warning_count}",
            f"- Info: {self.info_count}",
            "",
            "## Findings",
            "",
        ]

        if not self.findings:
            lines.append("No issues detected.")
            return "\n".join(lines)

        for index, finding in enumerate(self.findings, start=1):
            lines.extend([
                f"### {index}. [{finding.severity.upper()}] {finding.category}",
                "",
                f"**Issue:** {finding.message}",
                "",
                f"**Recommendation:** {finding.recommendation}",
                "",
            ])

            if finding.trace_id is not None:
                lines.extend([
                    f"**Trace ID:** `{finding.trace_id}`",
                    "",
                ])

            if finding.details:
                import json

                details = json.dumps(
                    finding.details,
                    indent=2,
                    default=str,
                )

                lines.extend([
                    "**Details:**",
                    "",
                    "```json",
                    details,
                    "```",
                    "",
                ])

        return "\n".join(lines).rstrip()
