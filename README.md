# AI Operational Excellence Governance POC

Python proof-of-concept demonstrating enterprise AI governance, Copilot Studio design review, and AI enablement programme tracking — built for an AI Operational Excellence & Enablement Lead role.

## What This Demonstrates

- **Enterprise AI Governance** — AI tool approval workflows, guardrail policy engine, responsible AI assurance checks, and duplication detection across 5 AI solution categories
- **Copilot Studio Design Review** — M365 platform standards validation, solution design scoring, adoption metrics tracking, and a reusable pattern library
- **AI Enablement Tracking** — Value realisation KPI frameworks, AI initiative lifecycle management, performance monitoring, and programme-level compliance scoring

## Modules

### `ai_governance_framework.py`
Enterprise AI governance framework with:
- `AiGovernanceFramework` — guardrail rule registry, tool approval workflows, responsible AI scoring
- `GuardrailRule` — per-category rules across `COPILOT`, `CHATBOT`, `RPA`, `GENERATIVE_AI`, `ML_API` with `CRITICAL`/`HIGH`/`MEDIUM`/`LOW` severity
- `AiToolRequest` — full approval lifecycle: `PENDING → UNDER_REVIEW → APPROVED / CONDITIONALLY_APPROVED / REJECTED`; duplication detection across approved tools
- `ResponsibleAiCheck` — per-dimension scoring across `TRANSPARENCY`, `FAIRNESS`, `PRIVACY`, `SECURITY`, `HUMAN_OVERSIGHT`, `ACCOUNTABILITY`; aggregated score and pass/fail assessment

### `copilot_design_reviewer.py`
Copilot Studio solution review engine with:
- `CopilotDesignReviewer` — design standard registry, automated solution reviews, adoption metrics store, pattern library
- `CopilotSolution` — security baseline check (`has_authentication` + `has_logging`), safety controls check (`has_data_loss_prevention` + `has_human_escalation`), enterprise readiness flag, 0–8 design score
- `DesignReview` — review lifecycle: `SUBMITTED → IN_REVIEW → APPROVED / REQUIRES_REWORK / REJECTED`; standard check results (`PASS`/`WARN`/`FAIL`) per registered standard
- `AdoptionMetric` — daily active users, task deflection rate, satisfaction score, error rate; `is_high_adoption()`, `is_effective()`, `is_healthy()` assessments

### `ai_enablement_tracker.py`
AI enablement programme tracker with:
- `AiEnablementTracker` — initiative registry, KPI store, performance monitor store, programme-level summary
- `ValueRealisationKpi` — achievement percentage, `ON_TRACK`/`AT_RISK`/`OFF_TRACK`/`ACHIEVED` status thresholds
- `AiInitiative` — `PLANNED → IN_FLIGHT → DELIVERED / PAUSED / CANCELLED` lifecycle; adoption rate, guardrail compliance flag
- `PerformanceMonitor` — uptime and error rate thresholds; 0–100 composite health score; alert detection

## Quick Start

```python
from ai_governance_framework import AiGovernanceFramework, GuardrailRule, AiToolRequest, ResponsibleAiCheck
from ai_governance_framework import AiToolCategory, GuardrailSeverity, ResponsibleAiDimension

# Set up governance framework
gov = AiGovernanceFramework("Acme Corp")

# Register a guardrail rule
gov.register_guardrail(GuardrailRule(
    rule_id="GR001", name="Copilot Authentication",
    category=AiToolCategory.COPILOT, severity=GuardrailSeverity.CRITICAL,
    description="All Copilot solutions must use enterprise SSO authentication.",
))

# Submit a tool request
request = AiToolRequest(
    request_id="REQ001", tool_name="HR FAQ Copilot",
    category=AiToolCategory.COPILOT, requestor_team="HR",
    business_justification="Automate HR query handling to reduce service desk load",
)
gov.submit_tool_request(request)

# Add responsible AI checks
gov.add_responsible_ai_check(ResponsibleAiCheck(
    check_id="CHK001", tool_request_id="REQ001",
    dimension=ResponsibleAiDimension.TRANSPARENCY, score=8.0,
    notes="Solution surfaces AI-generated responses with clear labelling"
))

# Check score and approve
if gov.responsible_ai_passed("REQ001"):
    request.approve()

print(gov.compliance_summary())
```

```python
from copilot_design_reviewer import CopilotDesignReviewer, CopilotSolution, Platform, PatternType

reviewer = CopilotDesignReviewer("Design Review Board")

solution = CopilotSolution(
    solution_id="SOL001", solution_name="HR FAQ Bot",
    platform=Platform.COPILOT_STUDIO, pattern_type=PatternType.FAQ_BOT,
    requesting_team="HR", description="Answers common HR questions",
    has_data_loss_prevention=True, has_authentication=True,
    has_logging=True, has_human_escalation=True, target_user_count=200,
)
reviewer.register_solution(solution)

review = reviewer.auto_review_solution(solution)
print(f"Review status: {review.status.value}")          # approved
print(f"Enterprise ready: {solution.is_enterprise_ready()}")  # True
print(f"Design score: {solution.design_score()}/8")    # 8/8
```

```python
from ai_enablement_tracker import AiEnablementTracker, AiInitiative, ValueRealisationKpi
from ai_enablement_tracker import InitiativeStatus, ValueType

tracker = AiEnablementTracker("AI Centre of Excellence")

tracker.register_initiative(AiInitiative(
    initiative_id="INI001", name="HR Copilot",
    business_team="HR", ai_tool="Copilot Studio",
    description="FAQ bot reducing HR service desk volume",
    status=InitiativeStatus.IN_FLIGHT,
    planned_user_count=200, actual_user_count=160,
))

tracker.add_kpi(ValueRealisationKpi(
    kpi_id="KPI001", initiative_id="INI001",
    value_type=ValueType.COST_SAVING,
    description="Annual service desk cost saving",
    target_value=120_000.0, current_value=96_000.0, unit="GBP",
))

print(tracker.programme_summary())
```

## Running Tests

```bash
pip install pytest
pytest tests/test_ai_opex_governance_poc.py -v
```

**118 tests — all passing.**

## Requirements

- Python 3.10+
- `pytest` (tests only)
