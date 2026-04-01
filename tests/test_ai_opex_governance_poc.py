"""Tests for AI Operational Excellence Governance POC — 80+ tests covering all three modules."""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from ai_governance_framework import (
    AiGovernanceFramework, GuardrailRule, AiToolRequest, ResponsibleAiCheck,
    AiToolCategory, ApprovalStatus, GuardrailSeverity, ComplianceResult, ResponsibleAiDimension,
)
from copilot_design_reviewer import (
    CopilotDesignReviewer, DesignStandard, CopilotSolution, DesignReview, AdoptionMetric,
    Platform, ReviewStatus, StandardCheckResult, PatternType,
)
from ai_enablement_tracker import (
    AiEnablementTracker, ValueRealisationKpi, AiInitiative, PerformanceMonitor,
    InitiativeStatus, ValueType, KpiStatus,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def framework():
    return AiGovernanceFramework("Acme Corp")


@pytest.fixture
def reviewer():
    return CopilotDesignReviewer("Alice Review")


@pytest.fixture
def tracker():
    return AiEnablementTracker("AI Enablement Programme")


@pytest.fixture
def guardrail_copilot():
    return GuardrailRule(
        rule_id="GR001", name="Copilot Authentication",
        category=AiToolCategory.COPILOT, severity=GuardrailSeverity.CRITICAL,
        description="Copilot solutions must use enterprise authentication.",
    )


@pytest.fixture
def tool_request():
    return AiToolRequest(
        request_id="REQ001", tool_name="Copilot Studio Bot",
        category=AiToolCategory.COPILOT, requestor_team="HR",
        business_justification="Automate HR queries",
    )


@pytest.fixture
def copilot_solution():
    return CopilotSolution(
        solution_id="SOL001", solution_name="HR FAQ Bot",
        platform=Platform.COPILOT_STUDIO, pattern_type=PatternType.FAQ_BOT,
        requesting_team="HR", description="Answers common HR questions",
        has_data_loss_prevention=True, has_authentication=True,
        has_logging=True, has_human_escalation=True, target_user_count=200,
    )


@pytest.fixture
def kpi():
    return ValueRealisationKpi(
        kpi_id="KPI001", initiative_id="INI001",
        value_type=ValueType.COST_SAVING,
        description="Annual cost saving from automation",
        target_value=100_000.0, current_value=0.0, unit="GBP",
    )


@pytest.fixture
def initiative():
    return AiInitiative(
        initiative_id="INI001", name="HR Copilot",
        business_team="HR", ai_tool="Copilot Studio",
        description="FAQ bot for HR queries",
        status=InitiativeStatus.IN_FLIGHT,
        planned_user_count=200, actual_user_count=150,
    )


@pytest.fixture
def monitor():
    return PerformanceMonitor(
        monitor_id="MON001", initiative_id="INI001",
        service_name="HR Copilot Service",
        uptime_pct=99.5, avg_response_ms=320.0, error_rate_pct=1.2,
    )


# ===========================================================================
# ai_governance_framework.py
# ===========================================================================

class TestGuardrailRule:
    def test_is_mandatory_true(self, guardrail_copilot):
        assert guardrail_copilot.is_mandatory() is True

    def test_is_mandatory_false(self):
        rule = GuardrailRule("GR002", "Optional Rule", AiToolCategory.CHATBOT,
                             GuardrailSeverity.LOW, "desc", mandatory=False)
        assert rule.is_mandatory() is False

    def test_is_critical_true(self, guardrail_copilot):
        assert guardrail_copilot.is_critical() is True

    def test_is_critical_false(self):
        rule = GuardrailRule("GR003", "High Rule", AiToolCategory.RPA,
                             GuardrailSeverity.HIGH, "desc")
        assert rule.is_critical() is False

    def test_severity_medium(self):
        rule = GuardrailRule("GR004", "Medium", AiToolCategory.ML_API,
                             GuardrailSeverity.MEDIUM, "desc")
        assert rule.severity == GuardrailSeverity.MEDIUM

    def test_category_generative_ai(self):
        rule = GuardrailRule("GR005", "GenAI", AiToolCategory.GENERATIVE_AI,
                             GuardrailSeverity.HIGH, "desc")
        assert rule.category == AiToolCategory.GENERATIVE_AI


class TestAiToolRequest:
    def test_initial_status_pending(self, tool_request):
        assert tool_request.status == ApprovalStatus.PENDING

    def test_approve(self, tool_request):
        tool_request.approve()
        assert tool_request.status == ApprovalStatus.APPROVED

    def test_approve_with_conditions(self, tool_request):
        tool_request.approve_with_conditions(["Must use SSO", "Annual review required"])
        assert tool_request.status == ApprovalStatus.CONDITIONALLY_APPROVED
        assert len(tool_request.conditions) == 2

    def test_reject(self, tool_request):
        tool_request.reject("Duplicate tool already approved")
        assert tool_request.status == ApprovalStatus.REJECTED
        assert tool_request.rejection_reason == "Duplicate tool already approved"

    def test_is_approved_after_approve(self, tool_request):
        tool_request.approve()
        assert tool_request.is_approved() is True

    def test_is_approved_conditional(self, tool_request):
        tool_request.approve_with_conditions(["Condition A"])
        assert tool_request.is_approved() is True

    def test_is_approved_pending_false(self, tool_request):
        assert tool_request.is_approved() is False

    def test_is_duplicate_false(self, tool_request):
        assert tool_request.is_duplicate() is False

    def test_is_duplicate_true(self):
        req = AiToolRequest("REQ002", "Duplicate Bot", AiToolCategory.COPILOT,
                            "Finance", "desc", duplicate_of="REQ001")
        assert req.is_duplicate() is True


class TestResponsibleAiCheck:
    def test_passes_above_threshold(self):
        check = ResponsibleAiCheck("CHK001", "REQ001", ResponsibleAiDimension.TRANSPARENCY, 7.5)
        assert check.passes() is True

    def test_passes_below_threshold(self):
        check = ResponsibleAiCheck("CHK002", "REQ001", ResponsibleAiDimension.FAIRNESS, 4.0)
        assert check.passes() is False

    def test_result_pass(self):
        check = ResponsibleAiCheck("CHK003", "REQ001", ResponsibleAiDimension.PRIVACY, 8.0)
        assert check.result() == ComplianceResult.PASS

    def test_result_warn(self):
        check = ResponsibleAiCheck("CHK004", "REQ001", ResponsibleAiDimension.SECURITY, 4.5)
        assert check.result() == ComplianceResult.WARN

    def test_result_fail(self):
        check = ResponsibleAiCheck("CHK005", "REQ001", ResponsibleAiDimension.HUMAN_OVERSIGHT, 2.0)
        assert check.result() == ComplianceResult.FAIL

    def test_custom_threshold(self):
        check = ResponsibleAiCheck("CHK006", "REQ001", ResponsibleAiDimension.ACCOUNTABILITY, 5.0)
        assert check.passes(threshold=5.0) is True


class TestAiGovernanceFramework:
    def test_register_and_get_guardrail(self, framework, guardrail_copilot):
        framework.register_guardrail(guardrail_copilot)
        assert framework.get_guardrail("GR001") is guardrail_copilot

    def test_get_guardrail_missing(self, framework):
        assert framework.get_guardrail("MISSING") is None

    def test_guardrails_by_category(self, framework, guardrail_copilot):
        framework.register_guardrail(guardrail_copilot)
        rpa_rule = GuardrailRule("GR_RPA", "RPA Rule", AiToolCategory.RPA,
                                 GuardrailSeverity.HIGH, "desc")
        framework.register_guardrail(rpa_rule)
        copilot_rules = framework.guardrails_by_category(AiToolCategory.COPILOT)
        assert len(copilot_rules) == 1
        assert copilot_rules[0].rule_id == "GR001"

    def test_mandatory_guardrails(self, framework, guardrail_copilot):
        framework.register_guardrail(guardrail_copilot)
        optional = GuardrailRule("GR_OPT", "Optional", AiToolCategory.CHATBOT,
                                 GuardrailSeverity.LOW, "desc", mandatory=False)
        framework.register_guardrail(optional)
        mandatory = framework.mandatory_guardrails()
        assert all(r.is_mandatory() for r in mandatory)
        assert len(mandatory) == 1

    def test_submit_and_get_tool_request(self, framework, tool_request):
        framework.submit_tool_request(tool_request)
        assert framework.get_tool_request("REQ001") is tool_request

    def test_pending_requests(self, framework, tool_request):
        framework.submit_tool_request(tool_request)
        assert len(framework.pending_requests()) == 1

    def test_approved_tools(self, framework, tool_request):
        tool_request.approve()
        framework.submit_tool_request(tool_request)
        assert len(framework.approved_tools()) == 1

    def test_rejected_tools(self, framework, tool_request):
        tool_request.reject("Not needed")
        framework.submit_tool_request(tool_request)
        assert len(framework.rejected_tools()) == 1

    def test_detect_duplicates(self, framework, tool_request):
        tool_request.approve()
        framework.submit_tool_request(tool_request)
        new_req = AiToolRequest("REQ_NEW", "Another Copilot", AiToolCategory.COPILOT,
                                "Finance", "desc")
        dupes = framework.detect_duplicates(new_req)
        assert len(dupes) == 1

    def test_detect_duplicates_different_category(self, framework, tool_request):
        tool_request.approve()
        framework.submit_tool_request(tool_request)
        rpa_req = AiToolRequest("REQ_RPA", "RPA Bot", AiToolCategory.RPA, "Ops", "desc")
        dupes = framework.detect_duplicates(rpa_req)
        assert len(dupes) == 0

    def test_responsible_ai_score(self, framework):
        checks = [
            ResponsibleAiCheck("C1", "REQ001", ResponsibleAiDimension.TRANSPARENCY, 8.0),
            ResponsibleAiCheck("C2", "REQ001", ResponsibleAiDimension.FAIRNESS, 7.0),
            ResponsibleAiCheck("C3", "REQ001", ResponsibleAiDimension.PRIVACY, 9.0),
        ]
        for c in checks:
            framework.add_responsible_ai_check(c)
        score = framework.responsible_ai_score("REQ001")
        assert score == round((8.0 + 7.0 + 9.0) / 3, 1)

    def test_responsible_ai_score_no_checks(self, framework):
        assert framework.responsible_ai_score("MISSING") == 0.0

    def test_responsible_ai_passed(self, framework):
        check = ResponsibleAiCheck("C4", "REQ002", ResponsibleAiDimension.SECURITY, 7.0)
        framework.add_responsible_ai_check(check)
        assert framework.responsible_ai_passed("REQ002") is True

    def test_responsible_ai_passed_fails(self, framework):
        check = ResponsibleAiCheck("C5", "REQ003", ResponsibleAiDimension.ACCOUNTABILITY, 3.0)
        framework.add_responsible_ai_check(check)
        assert framework.responsible_ai_passed("REQ003") is False

    def test_compliance_summary_keys(self, framework):
        summary = framework.compliance_summary()
        assert "organisation" in summary
        assert "total_requests" in summary
        assert "approved_tools" in summary


# ===========================================================================
# copilot_design_reviewer.py
# ===========================================================================

class TestDesignStandard:
    def test_is_mandatory_true(self):
        std = DesignStandard("STD001", "Authentication Required",
                             Platform.COPILOT_STUDIO, "Auth must be enterprise SSO")
        assert std.is_mandatory() is True

    def test_is_mandatory_false(self):
        std = DesignStandard("STD002", "Optional Logging",
                             Platform.M365_COPILOT, "Log to App Insights", mandatory=False)
        assert std.is_mandatory() is False


class TestCopilotSolution:
    def test_meets_security_baseline_true(self, copilot_solution):
        assert copilot_solution.meets_security_baseline() is True

    def test_meets_security_baseline_missing_auth(self):
        sol = CopilotSolution("S2", "No Auth", Platform.COPILOT_STUDIO,
                              PatternType.TASK_AUTOMATION, "Team", "desc",
                              has_authentication=False, has_logging=True)
        assert sol.meets_security_baseline() is False

    def test_has_safety_controls_true(self, copilot_solution):
        assert copilot_solution.has_safety_controls() is True

    def test_has_safety_controls_missing_dlp(self):
        sol = CopilotSolution("S3", "No DLP", Platform.COPILOT_STUDIO,
                              PatternType.DATA_RETRIEVAL, "Team", "desc",
                              has_data_loss_prevention=False, has_human_escalation=True)
        assert sol.has_safety_controls() is False

    def test_is_enterprise_ready_true(self, copilot_solution):
        assert copilot_solution.is_enterprise_ready() is True

    def test_is_enterprise_ready_false(self):
        sol = CopilotSolution("S4", "Bare", Platform.COPILOT_STUDIO,
                              PatternType.FAQ_BOT, "Team", "desc")
        assert sol.is_enterprise_ready() is False

    def test_design_score_full(self, copilot_solution):
        assert copilot_solution.design_score() == 8

    def test_design_score_zero(self):
        sol = CopilotSolution("S5", "Empty", Platform.TEAMS_BOT,
                              PatternType.WORKFLOW_ORCHESTRATION, "Ops", "desc")
        assert sol.design_score() == 0

    def test_design_score_partial(self):
        sol = CopilotSolution("S6", "Partial", Platform.POWER_AUTOMATE,
                              PatternType.DOCUMENT_SUMMARISATION, "Legal", "desc",
                              has_authentication=True, has_logging=True)
        assert sol.design_score() == 4


class TestDesignReview:
    def test_add_finding(self):
        review = DesignReview("REV001", "SOL001", "Alice")
        review.add_finding("Missing DLP")
        assert "Missing DLP" in review.findings

    def test_add_condition(self):
        review = DesignReview("REV002", "SOL001", "Alice")
        review.add_condition("Must add human escalation within 30 days")
        assert len(review.conditions) == 1

    def test_approve(self):
        review = DesignReview("REV003", "SOL001", "Alice")
        review.approve()
        assert review.status == ReviewStatus.APPROVED
        assert review.is_approved() is True

    def test_requires_rework(self):
        review = DesignReview("REV004", "SOL001", "Alice")
        review.requires_rework(["No authentication", "No logging"])
        assert review.status == ReviewStatus.REQUIRES_REWORK
        assert len(review.findings) == 2

    def test_reject(self):
        review = DesignReview("REV005", "SOL001", "Alice")
        review.reject("Violates data residency policy")
        assert review.status == ReviewStatus.REJECTED
        assert not review.is_approved()

    def test_failed_standards(self):
        review = DesignReview("REV006", "SOL001", "Alice")
        review.standard_results["STD001"] = StandardCheckResult.FAIL
        review.standard_results["STD002"] = StandardCheckResult.PASS
        failed = review.failed_standards()
        assert "STD001" in failed
        assert "STD002" not in failed

    def test_passing_standards(self):
        review = DesignReview("REV007", "SOL001", "Alice")
        review.standard_results["STD001"] = StandardCheckResult.PASS
        review.standard_results["STD002"] = StandardCheckResult.WARN
        passing = review.passing_standards()
        assert "STD001" in passing
        assert "STD002" not in passing


class TestAdoptionMetric:
    def test_is_high_adoption_true(self):
        m = AdoptionMetric("SOL001", "2025-Q1", daily_active_users=75)
        assert m.is_high_adoption() is True

    def test_is_high_adoption_false(self):
        m = AdoptionMetric("SOL001", "2025-Q1", daily_active_users=20)
        assert m.is_high_adoption() is False

    def test_is_effective_true(self):
        m = AdoptionMetric("SOL001", "2025-Q1", task_deflection_rate_pct=70.0)
        assert m.is_effective() is True

    def test_is_effective_false(self):
        m = AdoptionMetric("SOL001", "2025-Q1", task_deflection_rate_pct=40.0)
        assert m.is_effective() is False

    def test_is_healthy_true(self):
        m = AdoptionMetric("SOL001", "2025-Q1", error_rate_pct=2.0, satisfaction_score=4.0)
        assert m.is_healthy() is True

    def test_is_healthy_false_high_error(self):
        m = AdoptionMetric("SOL001", "2025-Q1", error_rate_pct=8.0, satisfaction_score=4.0)
        assert m.is_healthy() is False

    def test_is_healthy_false_low_satisfaction(self):
        m = AdoptionMetric("SOL001", "2025-Q1", error_rate_pct=1.0, satisfaction_score=2.5)
        assert m.is_healthy() is False


class TestCopilotDesignReviewer:
    def test_register_and_get_standard(self, reviewer):
        std = DesignStandard("STD001", "Auth", Platform.COPILOT_STUDIO, "Auth required")
        reviewer.register_standard(std)
        assert reviewer.get_standard("STD001") is std

    def test_get_standard_missing(self, reviewer):
        assert reviewer.get_standard("MISSING") is None

    def test_mandatory_standards_for_platform(self, reviewer):
        std1 = DesignStandard("STD001", "Auth", Platform.COPILOT_STUDIO, "desc")
        std2 = DesignStandard("STD002", "Optional", Platform.COPILOT_STUDIO, "desc", mandatory=False)
        std3 = DesignStandard("STD003", "M365 Auth", Platform.M365_COPILOT, "desc")
        reviewer.register_standard(std1)
        reviewer.register_standard(std2)
        reviewer.register_standard(std3)
        mandatory = reviewer.mandatory_standards_for_platform(Platform.COPILOT_STUDIO)
        assert len(mandatory) == 1
        assert mandatory[0].standard_id == "STD001"

    def test_register_and_get_solution(self, reviewer, copilot_solution):
        reviewer.register_solution(copilot_solution)
        assert reviewer.get_solution("SOL001") is copilot_solution

    def test_solutions_by_platform(self, reviewer, copilot_solution):
        reviewer.register_solution(copilot_solution)
        teams_sol = CopilotSolution("SOL002", "Teams Bot", Platform.TEAMS_BOT,
                                    PatternType.FAQ_BOT, "Ops", "desc")
        reviewer.register_solution(teams_sol)
        studio_solutions = reviewer.solutions_by_platform(Platform.COPILOT_STUDIO)
        assert len(studio_solutions) == 1

    def test_enterprise_ready_solutions(self, reviewer, copilot_solution):
        reviewer.register_solution(copilot_solution)
        bare = CopilotSolution("SOL003", "Bare Bot", Platform.SHAREPOINT,
                               PatternType.DATA_RETRIEVAL, "IT", "desc")
        reviewer.register_solution(bare)
        ready = reviewer.enterprise_ready_solutions()
        assert len(ready) == 1
        assert ready[0].solution_id == "SOL001"

    def test_auto_review_solution_approved(self, reviewer, copilot_solution):
        reviewer.register_solution(copilot_solution)
        review = reviewer.auto_review_solution(copilot_solution)
        assert review.is_approved()
        assert len(review.findings) == 0

    def test_auto_review_solution_requires_rework(self, reviewer):
        bare = CopilotSolution("SOL004", "Bare", Platform.COPILOT_STUDIO,
                               PatternType.TASK_AUTOMATION, "Finance", "desc")
        reviewer.register_solution(bare)
        review = reviewer.auto_review_solution(bare)
        assert review.status == ReviewStatus.REQUIRES_REWORK
        assert len(review.findings) > 0

    def test_auto_review_auth_standard_fail(self, reviewer):
        std = DesignStandard("STD_AUTH", "Authentication Standard",
                             Platform.COPILOT_STUDIO, "Must have authentication")
        reviewer.register_standard(std)
        sol = CopilotSolution("SOL005", "No Auth Sol", Platform.COPILOT_STUDIO,
                              PatternType.FAQ_BOT, "HR", "desc",
                              has_authentication=False, has_logging=True,
                              has_data_loss_prevention=True, has_human_escalation=True)
        review = reviewer.auto_review_solution(sol)
        assert review.standard_results.get("STD_AUTH") == StandardCheckResult.FAIL

    def test_record_and_latest_metric(self, reviewer, copilot_solution):
        reviewer.register_solution(copilot_solution)
        m1 = AdoptionMetric("SOL001", "2025-Q1", daily_active_users=30)
        m2 = AdoptionMetric("SOL001", "2025-Q2", daily_active_users=80)
        reviewer.record_adoption_metric(m1)
        reviewer.record_adoption_metric(m2)
        latest = reviewer.latest_metric("SOL001")
        assert latest.daily_active_users == 80

    def test_latest_metric_none(self, reviewer):
        assert reviewer.latest_metric("UNKNOWN") is None

    def test_high_performing_solutions(self, reviewer, copilot_solution):
        reviewer.register_solution(copilot_solution)
        metric = AdoptionMetric("SOL001", "2025-Q2", daily_active_users=100,
                                task_deflection_rate_pct=75.0)
        reviewer.record_adoption_metric(metric)
        high = reviewer.high_performing_solutions()
        assert len(high) == 1

    def test_add_and_get_patterns(self, reviewer):
        reviewer.add_pattern(PatternType.FAQ_BOT, "Use Adaptive Cards for response formatting")
        reviewer.add_pattern(PatternType.FAQ_BOT, "Integrate with SharePoint knowledge base")
        patterns = reviewer.patterns_for_type(PatternType.FAQ_BOT)
        assert len(patterns) == 2

    def test_patterns_empty_type(self, reviewer):
        assert reviewer.patterns_for_type(PatternType.WORKFLOW_ORCHESTRATION) == []

    def test_reviewer_summary_keys(self, reviewer):
        summary = reviewer.reviewer_summary()
        assert "reviewer" in summary
        assert "total_solutions" in summary
        assert "enterprise_ready" in summary


# ===========================================================================
# ai_enablement_tracker.py
# ===========================================================================

class TestValueRealisationKpi:
    def test_achievement_pct(self, kpi):
        kpi.current_value = 75_000.0
        assert kpi.achievement_pct() == 75.0

    def test_achievement_pct_zero_target(self):
        kpi = ValueRealisationKpi("K2", "INI001", ValueType.TIME_SAVING, "desc", target_value=0)
        assert kpi.achievement_pct() == 0.0

    def test_status_achieved(self, kpi):
        kpi.current_value = 100_000.0
        assert kpi.status() == KpiStatus.ACHIEVED

    def test_status_on_track(self, kpi):
        kpi.current_value = 80_000.0
        assert kpi.status() == KpiStatus.ON_TRACK

    def test_status_at_risk(self, kpi):
        kpi.current_value = 50_000.0
        assert kpi.status() == KpiStatus.AT_RISK

    def test_status_off_track(self, kpi):
        kpi.current_value = 20_000.0
        assert kpi.status() == KpiStatus.OFF_TRACK

    def test_is_achieved_true(self, kpi):
        kpi.current_value = 100_000.0
        assert kpi.is_achieved() is True

    def test_is_achieved_false(self, kpi):
        assert kpi.is_achieved() is False

    def test_update_returns_status(self, kpi):
        status = kpi.update(90_000.0)
        assert status == KpiStatus.ON_TRACK
        assert kpi.current_value == 90_000.0


class TestAiInitiative:
    def test_is_active_true(self, initiative):
        assert initiative.is_active() is True

    def test_is_active_false_planned(self):
        ini = AiInitiative("I2", "Planned Bot", "IT", "Claude", "desc",
                           status=InitiativeStatus.PLANNED)
        assert ini.is_active() is False

    def test_is_delivered_true(self):
        ini = AiInitiative("I3", "Done Bot", "Finance", "GPT", "desc",
                           status=InitiativeStatus.DELIVERED)
        assert ini.is_delivered() is True

    def test_is_delivered_false(self, initiative):
        assert initiative.is_delivered() is False

    def test_adoption_rate_pct(self, initiative):
        assert initiative.adoption_rate_pct() == 75.0

    def test_adoption_rate_pct_zero_planned(self):
        ini = AiInitiative("I4", "No Plan", "Ops", "RPA", "desc", planned_user_count=0)
        assert ini.adoption_rate_pct() == 0.0

    def test_is_compliant_true(self, initiative):
        assert initiative.is_compliant() is True

    def test_is_compliant_false(self):
        ini = AiInitiative("I5", "Bad Bot", "Legal", "Claude", "desc",
                           within_guardrails=False)
        assert ini.is_compliant() is False


class TestPerformanceMonitor:
    def test_is_healthy_true(self, monitor):
        assert monitor.is_healthy() is True

    def test_is_healthy_false_low_uptime(self):
        m = PerformanceMonitor("M2", "INI001", "Svc", uptime_pct=98.0, error_rate_pct=1.0)
        assert m.is_healthy() is False

    def test_is_healthy_false_high_error(self):
        m = PerformanceMonitor("M3", "INI001", "Svc", uptime_pct=99.5, error_rate_pct=6.0)
        assert m.is_healthy() is False

    def test_needs_alert_false(self, monitor):
        assert monitor.needs_alert() is False

    def test_needs_alert_true(self):
        m = PerformanceMonitor("M4", "INI001", "Svc", uptime_pct=97.0, error_rate_pct=2.0)
        assert m.needs_alert() is True

    def test_health_score_perfect(self):
        m = PerformanceMonitor("M5", "INI001", "Svc", uptime_pct=100.0, error_rate_pct=0.0)
        assert m.health_score() == 100.0

    def test_health_score_range(self, monitor):
        score = monitor.health_score()
        assert 0.0 <= score <= 100.0


class TestAiEnablementTracker:
    def test_register_and_get_initiative(self, tracker, initiative):
        tracker.register_initiative(initiative)
        assert tracker.get_initiative("INI001") is initiative

    def test_get_initiative_missing(self, tracker):
        assert tracker.get_initiative("MISSING") is None

    def test_active_initiatives(self, tracker, initiative):
        tracker.register_initiative(initiative)
        paused = AiInitiative("INI002", "Paused", "HR", "tool", "desc",
                              status=InitiativeStatus.PAUSED)
        tracker.register_initiative(paused)
        active = tracker.active_initiatives()
        assert len(active) == 1
        assert active[0].initiative_id == "INI001"

    def test_delivered_initiatives(self, tracker):
        delivered = AiInitiative("INI003", "Delivered", "Finance", "tool", "desc",
                                  status=InitiativeStatus.DELIVERED, delivery_on_time=True)
        tracker.register_initiative(delivered)
        assert len(tracker.delivered_initiatives()) == 1

    def test_on_time_delivery_rate(self, tracker):
        d1 = AiInitiative("INI004", "D1", "A", "t", "d", status=InitiativeStatus.DELIVERED, delivery_on_time=True)
        d2 = AiInitiative("INI005", "D2", "B", "t", "d", status=InitiativeStatus.DELIVERED, delivery_on_time=False)
        tracker.register_initiative(d1)
        tracker.register_initiative(d2)
        assert tracker.on_time_delivery_rate() == 50.0

    def test_on_time_delivery_rate_no_delivered(self, tracker, initiative):
        tracker.register_initiative(initiative)
        assert tracker.on_time_delivery_rate() == 0.0

    def test_guardrail_compliance_rate(self, tracker, initiative):
        tracker.register_initiative(initiative)
        non_compliant = AiInitiative("INI006", "Bad", "IT", "tool", "desc",
                                      within_guardrails=False)
        tracker.register_initiative(non_compliant)
        assert tracker.guardrail_compliance_rate() == 50.0

    def test_guardrail_compliance_rate_empty(self, tracker):
        assert tracker.guardrail_compliance_rate() == 0.0

    def test_add_and_get_kpi(self, tracker, kpi):
        tracker.add_kpi(kpi)
        assert tracker.get_kpi("KPI001") is kpi

    def test_kpis_for_initiative(self, tracker, kpi):
        tracker.add_kpi(kpi)
        other = ValueRealisationKpi("KPI002", "INI999", ValueType.TIME_SAVING, "d", 1000)
        tracker.add_kpi(other)
        result = tracker.kpis_for_initiative("INI001")
        assert len(result) == 1

    def test_achieved_kpis(self, tracker, kpi):
        kpi.current_value = 100_000.0
        tracker.add_kpi(kpi)
        assert len(tracker.achieved_kpis()) == 1

    def test_at_risk_kpis(self, tracker, kpi):
        kpi.current_value = 50_000.0
        tracker.add_kpi(kpi)
        assert len(tracker.at_risk_kpis()) == 1

    def test_off_track_kpis(self, tracker, kpi):
        kpi.current_value = 20_000.0
        tracker.add_kpi(kpi)
        assert len(tracker.off_track_kpis()) == 1

    def test_overall_kpi_achievement(self, tracker, kpi):
        kpi.current_value = 60_000.0
        tracker.add_kpi(kpi)
        assert tracker.overall_kpi_achievement() == 60.0

    def test_overall_kpi_achievement_empty(self, tracker):
        assert tracker.overall_kpi_achievement() == 0.0

    def test_add_monitor_and_unhealthy(self, tracker):
        healthy = PerformanceMonitor("M1", "INI001", "Svc A", uptime_pct=99.5, error_rate_pct=0.5)
        unhealthy = PerformanceMonitor("M2", "INI001", "Svc B", uptime_pct=97.0, error_rate_pct=2.0)
        tracker.add_monitor(healthy)
        tracker.add_monitor(unhealthy)
        assert len(tracker.unhealthy_services()) == 1

    def test_programme_summary_keys(self, tracker):
        summary = tracker.programme_summary()
        assert "programme" in summary
        assert "total_initiatives" in summary
        assert "overall_kpi_achievement" in summary
        assert "unhealthy_services" in summary

    def test_compliant_initiatives(self, tracker, initiative):
        tracker.register_initiative(initiative)
        non_compliant = AiInitiative("INI007", "NonComp", "IT", "t", "d", within_guardrails=False)
        tracker.register_initiative(non_compliant)
        compliant = tracker.compliant_initiatives()
        assert len(compliant) == 1
