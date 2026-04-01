"""Copilot design reviewer — Copilot Studio solution reviews, M365 standards validation, adoption metrics."""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Platform(Enum):
    COPILOT_STUDIO = "copilot_studio"
    M365_COPILOT = "m365_copilot"
    POWER_AUTOMATE = "power_automate"
    TEAMS_BOT = "teams_bot"
    SHAREPOINT = "sharepoint"


class ReviewStatus(Enum):
    SUBMITTED = "submitted"
    IN_REVIEW = "in_review"
    APPROVED = "approved"
    REQUIRES_REWORK = "requires_rework"
    REJECTED = "rejected"


class StandardCheckResult(Enum):
    PASS = "pass"
    WARN = "warn"
    FAIL = "fail"


class PatternType(Enum):
    FAQ_BOT = "faq_bot"
    TASK_AUTOMATION = "task_automation"
    DATA_RETRIEVAL = "data_retrieval"
    WORKFLOW_ORCHESTRATION = "workflow_orchestration"
    DOCUMENT_SUMMARISATION = "document_summarisation"


@dataclass
class DesignStandard:
    standard_id: str
    name: str
    platform: Platform
    description: str
    mandatory: bool = True

    def is_mandatory(self) -> bool:
        return self.mandatory


@dataclass
class CopilotSolution:
    solution_id: str
    solution_name: str
    platform: Platform
    pattern_type: PatternType
    requesting_team: str
    description: str
    has_data_loss_prevention: bool = False
    has_authentication: bool = False
    has_logging: bool = False
    has_human_escalation: bool = False
    target_user_count: int = 0

    def meets_security_baseline(self) -> bool:
        return self.has_authentication and self.has_logging

    def has_safety_controls(self) -> bool:
        return self.has_data_loss_prevention and self.has_human_escalation

    def is_enterprise_ready(self) -> bool:
        return self.meets_security_baseline() and self.has_safety_controls()

    def design_score(self) -> int:
        score = 0
        if self.has_data_loss_prevention:
            score += 2
        if self.has_authentication:
            score += 2
        if self.has_logging:
            score += 2
        if self.has_human_escalation:
            score += 2
        return score


@dataclass
class DesignReview:
    review_id: str
    solution_id: str
    reviewer: str
    status: ReviewStatus = ReviewStatus.SUBMITTED
    findings: list[str] = field(default_factory=list)
    conditions: list[str] = field(default_factory=list)
    standard_results: dict[str, StandardCheckResult] = field(default_factory=dict)

    def add_finding(self, finding: str) -> None:
        self.findings.append(finding)

    def add_condition(self, condition: str) -> None:
        self.conditions.append(condition)

    def approve(self) -> None:
        self.status = ReviewStatus.APPROVED

    def requires_rework(self, findings: list[str]) -> None:
        self.findings.extend(findings)
        self.status = ReviewStatus.REQUIRES_REWORK

    def reject(self, reason: str) -> None:
        self.findings.append(reason)
        self.status = ReviewStatus.REJECTED

    def is_approved(self) -> bool:
        return self.status == ReviewStatus.APPROVED

    def failed_standards(self) -> list[str]:
        return [k for k, v in self.standard_results.items() if v == StandardCheckResult.FAIL]

    def passing_standards(self) -> list[str]:
        return [k for k, v in self.standard_results.items() if v == StandardCheckResult.PASS]


@dataclass
class AdoptionMetric:
    solution_id: str
    period: str
    daily_active_users: int = 0
    total_interactions: int = 0
    task_deflection_rate_pct: float = 0.0
    satisfaction_score: float = 0.0
    error_rate_pct: float = 0.0

    def is_high_adoption(self, dau_threshold: int = 50) -> bool:
        return self.daily_active_users >= dau_threshold

    def is_effective(self, deflection_threshold: float = 60.0) -> bool:
        return self.task_deflection_rate_pct >= deflection_threshold

    def is_healthy(self) -> bool:
        return self.error_rate_pct < 5.0 and self.satisfaction_score >= 3.5


class CopilotDesignReviewer:
    """Reviews Copilot Studio solutions against M365 platform standards with adoption metrics tracking."""

    def __init__(self, reviewer_name: str):
        self.reviewer_name = reviewer_name
        self._standards: dict[str, DesignStandard] = {}
        self._solutions: dict[str, CopilotSolution] = {}
        self._reviews: dict[str, DesignReview] = {}
        self._adoption_metrics: dict[str, list[AdoptionMetric]] = {}
        self._pattern_library: dict[PatternType, list[str]] = {}

    def register_standard(self, standard: DesignStandard) -> None:
        self._standards[standard.standard_id] = standard

    def get_standard(self, standard_id: str) -> Optional[DesignStandard]:
        return self._standards.get(standard_id)

    def mandatory_standards_for_platform(self, platform: Platform) -> list[DesignStandard]:
        return [s for s in self._standards.values()
                if s.platform == platform and s.is_mandatory()]

    def register_solution(self, solution: CopilotSolution) -> None:
        self._solutions[solution.solution_id] = solution

    def get_solution(self, solution_id: str) -> Optional[CopilotSolution]:
        return self._solutions.get(solution_id)

    def solutions_by_platform(self, platform: Platform) -> list[CopilotSolution]:
        return [s for s in self._solutions.values() if s.platform == platform]

    def enterprise_ready_solutions(self) -> list[CopilotSolution]:
        return [s for s in self._solutions.values() if s.is_enterprise_ready()]

    def submit_review(self, review: DesignReview) -> None:
        self._reviews[review.review_id] = review

    def get_review(self, review_id: str) -> Optional[DesignReview]:
        return self._reviews.get(review_id)

    def auto_review_solution(self, solution: CopilotSolution) -> DesignReview:
        """Automatically reviews a solution against registered standards."""
        review = DesignReview(
            review_id=f"REV_{solution.solution_id}",
            solution_id=solution.solution_id,
            reviewer=self.reviewer_name,
        )

        # Check security baseline
        if not solution.meets_security_baseline():
            review.add_finding("Missing authentication or logging — security baseline not met")
        if not solution.has_safety_controls():
            review.add_finding("Missing DLP or human escalation — safety controls incomplete")

        # Run registered mandatory standards
        mandatory = self.mandatory_standards_for_platform(solution.platform)
        for std in mandatory:
            # Simple heuristic checks
            if "authentication" in std.name.lower() and not solution.has_authentication:
                review.standard_results[std.standard_id] = StandardCheckResult.FAIL
            elif "logging" in std.name.lower() and not solution.has_logging:
                review.standard_results[std.standard_id] = StandardCheckResult.FAIL
            else:
                review.standard_results[std.standard_id] = StandardCheckResult.PASS

        if review.findings:
            review.status = ReviewStatus.REQUIRES_REWORK
        else:
            review.approve()

        self._reviews[review.review_id] = review
        return review

    def record_adoption_metric(self, metric: AdoptionMetric) -> None:
        if metric.solution_id not in self._adoption_metrics:
            self._adoption_metrics[metric.solution_id] = []
        self._adoption_metrics[metric.solution_id].append(metric)

    def latest_metric(self, solution_id: str) -> Optional[AdoptionMetric]:
        metrics = self._adoption_metrics.get(solution_id, [])
        return metrics[-1] if metrics else None

    def high_performing_solutions(self) -> list[CopilotSolution]:
        result = []
        for solution in self._solutions.values():
            metric = self.latest_metric(solution.solution_id)
            if metric and metric.is_high_adoption() and metric.is_effective():
                result.append(solution)
        return result

    def add_pattern(self, pattern_type: PatternType, pattern_description: str) -> None:
        if pattern_type not in self._pattern_library:
            self._pattern_library[pattern_type] = []
        self._pattern_library[pattern_type].append(pattern_description)

    def patterns_for_type(self, pattern_type: PatternType) -> list[str]:
        return self._pattern_library.get(pattern_type, [])

    def reviewer_summary(self) -> dict:
        return {
            "reviewer": self.reviewer_name,
            "total_standards": len(self._standards),
            "total_solutions": len(self._solutions),
            "total_reviews": len(self._reviews),
            "approved_reviews": sum(1 for r in self._reviews.values() if r.is_approved()),
            "enterprise_ready": len(self.enterprise_ready_solutions()),
            "pattern_categories": len(self._pattern_library),
        }
