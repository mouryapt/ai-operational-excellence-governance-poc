"""AI governance framework — tool approval workflows, guardrail policies, compliance scoring, responsible AI."""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class AiToolCategory(Enum):
    COPILOT = "copilot"
    CHATBOT = "chatbot"
    RPA = "rpa"
    GENERATIVE_AI = "generative_ai"
    ML_API = "ml_api"


class ApprovalStatus(Enum):
    PENDING = "pending"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    CONDITIONALLY_APPROVED = "conditionally_approved"


class GuardrailSeverity(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ComplianceResult(Enum):
    PASS = "pass"
    WARN = "warn"
    FAIL = "fail"


class ResponsibleAiDimension(Enum):
    TRANSPARENCY = "transparency"
    FAIRNESS = "fairness"
    PRIVACY = "privacy"
    SECURITY = "security"
    HUMAN_OVERSIGHT = "human_oversight"
    ACCOUNTABILITY = "accountability"


@dataclass
class GuardrailRule:
    rule_id: str
    name: str
    category: AiToolCategory
    severity: GuardrailSeverity
    description: str
    mandatory: bool = True

    def is_mandatory(self) -> bool:
        return self.mandatory

    def is_critical(self) -> bool:
        return self.severity == GuardrailSeverity.CRITICAL


@dataclass
class AiToolRequest:
    request_id: str
    tool_name: str
    category: AiToolCategory
    requestor_team: str
    business_justification: str
    status: ApprovalStatus = ApprovalStatus.PENDING
    rejection_reason: Optional[str] = None
    conditions: list[str] = field(default_factory=list)
    duplicate_of: Optional[str] = None

    def is_duplicate(self) -> bool:
        return self.duplicate_of is not None

    def approve(self) -> None:
        self.status = ApprovalStatus.APPROVED

    def approve_with_conditions(self, conditions: list[str]) -> None:
        self.conditions = conditions
        self.status = ApprovalStatus.CONDITIONALLY_APPROVED

    def reject(self, reason: str) -> None:
        self.status = ApprovalStatus.REJECTED
        self.rejection_reason = reason

    def is_approved(self) -> bool:
        return self.status in (ApprovalStatus.APPROVED, ApprovalStatus.CONDITIONALLY_APPROVED)


@dataclass
class ResponsibleAiCheck:
    check_id: str
    tool_request_id: str
    dimension: ResponsibleAiDimension
    score: float  # 0-10
    notes: Optional[str] = None

    def passes(self, threshold: float = 6.0) -> bool:
        return self.score >= threshold

    def result(self, threshold: float = 6.0) -> ComplianceResult:
        if self.score >= threshold:
            return ComplianceResult.PASS
        if self.score >= threshold * 0.7:
            return ComplianceResult.WARN
        return ComplianceResult.FAIL


class AiGovernanceFramework:
    """Enterprise AI governance: tool approval workflows, guardrail rules, compliance scoring, responsible AI."""

    def __init__(self, organisation_name: str):
        self.organisation_name = organisation_name
        self._guardrail_rules: dict[str, GuardrailRule] = {}
        self._tool_requests: dict[str, AiToolRequest] = {}
        self._responsible_ai_checks: dict[str, list[ResponsibleAiCheck]] = {}

    def register_guardrail(self, rule: GuardrailRule) -> None:
        self._guardrail_rules[rule.rule_id] = rule

    def get_guardrail(self, rule_id: str) -> Optional[GuardrailRule]:
        return self._guardrail_rules.get(rule_id)

    def guardrails_by_category(self, category: AiToolCategory) -> list[GuardrailRule]:
        return [r for r in self._guardrail_rules.values() if r.category == category]

    def mandatory_guardrails(self) -> list[GuardrailRule]:
        return [r for r in self._guardrail_rules.values() if r.is_mandatory()]

    def submit_tool_request(self, request: AiToolRequest) -> None:
        self._tool_requests[request.request_id] = request

    def get_tool_request(self, request_id: str) -> Optional[AiToolRequest]:
        return self._tool_requests.get(request_id)

    def pending_requests(self) -> list[AiToolRequest]:
        return [r for r in self._tool_requests.values()
                if r.status in (ApprovalStatus.PENDING, ApprovalStatus.UNDER_REVIEW)]

    def approved_tools(self) -> list[AiToolRequest]:
        return [r for r in self._tool_requests.values() if r.is_approved()]

    def rejected_tools(self) -> list[AiToolRequest]:
        return [r for r in self._tool_requests.values() if r.status == ApprovalStatus.REJECTED]

    def detect_duplicates(self, new_request: AiToolRequest) -> list[AiToolRequest]:
        """Returns existing approved tools in the same category that may duplicate the new request."""
        return [r for r in self.approved_tools()
                if r.category == new_request.category and r.tool_name != new_request.tool_name]

    def add_responsible_ai_check(self, check: ResponsibleAiCheck) -> None:
        if check.tool_request_id not in self._responsible_ai_checks:
            self._responsible_ai_checks[check.tool_request_id] = []
        self._responsible_ai_checks[check.tool_request_id].append(check)

    def responsible_ai_score(self, request_id: str) -> float:
        checks = self._responsible_ai_checks.get(request_id, [])
        if not checks:
            return 0.0
        return round(sum(c.score for c in checks) / len(checks), 1)

    def responsible_ai_passed(self, request_id: str, threshold: float = 6.0) -> bool:
        checks = self._responsible_ai_checks.get(request_id, [])
        if not checks:
            return False
        return all(c.passes(threshold) for c in checks)

    def compliance_summary(self) -> dict:
        return {
            "organisation": self.organisation_name,
            "guardrail_rules": len(self._guardrail_rules),
            "mandatory_guardrails": len(self.mandatory_guardrails()),
            "total_requests": len(self._tool_requests),
            "pending_requests": len(self.pending_requests()),
            "approved_tools": len(self.approved_tools()),
            "rejected_tools": len(self.rejected_tools()),
        }
