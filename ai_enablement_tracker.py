"""AI enablement tracker — AI initiative tracking, value realisation KPIs, adoption metrics, performance monitoring."""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class InitiativeStatus(Enum):
    PLANNED = "planned"
    IN_FLIGHT = "in_flight"
    DELIVERED = "delivered"
    PAUSED = "paused"
    CANCELLED = "cancelled"


class ValueType(Enum):
    COST_SAVING = "cost_saving"
    TIME_SAVING = "time_saving"
    QUALITY_IMPROVEMENT = "quality_improvement"
    RISK_REDUCTION = "risk_reduction"
    REVENUE_ENABLEMENT = "revenue_enablement"


class KpiStatus(Enum):
    ON_TRACK = "on_track"
    AT_RISK = "at_risk"
    OFF_TRACK = "off_track"
    ACHIEVED = "achieved"


@dataclass
class ValueRealisationKpi:
    kpi_id: str
    initiative_id: str
    value_type: ValueType
    description: str
    target_value: float
    current_value: float = 0.0
    unit: str = ""

    def achievement_pct(self) -> float:
        if self.target_value == 0:
            return 0.0
        return round(self.current_value / self.target_value * 100, 1)

    def status(self) -> KpiStatus:
        pct = self.achievement_pct()
        if pct >= 100:
            return KpiStatus.ACHIEVED
        if pct >= 70:
            return KpiStatus.ON_TRACK
        if pct >= 40:
            return KpiStatus.AT_RISK
        return KpiStatus.OFF_TRACK

    def is_achieved(self) -> bool:
        return self.status() == KpiStatus.ACHIEVED

    def update(self, new_value: float) -> KpiStatus:
        self.current_value = new_value
        return self.status()


@dataclass
class AiInitiative:
    initiative_id: str
    name: str
    business_team: str
    ai_tool: str
    description: str
    status: InitiativeStatus = InitiativeStatus.PLANNED
    within_guardrails: bool = True
    delivery_on_time: bool = True
    planned_user_count: int = 0
    actual_user_count: int = 0

    def is_active(self) -> bool:
        return self.status == InitiativeStatus.IN_FLIGHT

    def is_delivered(self) -> bool:
        return self.status == InitiativeStatus.DELIVERED

    def adoption_rate_pct(self) -> float:
        if self.planned_user_count == 0:
            return 0.0
        return round(self.actual_user_count / self.planned_user_count * 100, 1)

    def is_compliant(self) -> bool:
        return self.within_guardrails


@dataclass
class PerformanceMonitor:
    monitor_id: str
    initiative_id: str
    service_name: str
    uptime_pct: float = 100.0
    avg_response_ms: float = 0.0
    error_rate_pct: float = 0.0
    alert_threshold_uptime: float = 99.0
    alert_threshold_error_rate: float = 5.0

    def is_healthy(self) -> bool:
        return self.uptime_pct >= self.alert_threshold_uptime and \
               self.error_rate_pct < self.alert_threshold_error_rate

    def needs_alert(self) -> bool:
        return not self.is_healthy()

    def health_score(self) -> float:
        """0-100 health score based on uptime and error rate."""
        uptime_score = min(100.0, self.uptime_pct)
        error_score = max(0.0, 100.0 - self.error_rate_pct * 10)
        return round((uptime_score + error_score) / 2, 1)


class AiEnablementTracker:
    """Tracks AI enablement initiatives, value realisation KPIs, adoption metrics, and performance monitoring."""

    def __init__(self, programme_name: str):
        self.programme_name = programme_name
        self._initiatives: dict[str, AiInitiative] = {}
        self._kpis: dict[str, ValueRealisationKpi] = {}
        self._monitors: dict[str, PerformanceMonitor] = {}

    def register_initiative(self, initiative: AiInitiative) -> None:
        self._initiatives[initiative.initiative_id] = initiative

    def get_initiative(self, initiative_id: str) -> Optional[AiInitiative]:
        return self._initiatives.get(initiative_id)

    def active_initiatives(self) -> list[AiInitiative]:
        return [i for i in self._initiatives.values() if i.is_active()]

    def delivered_initiatives(self) -> list[AiInitiative]:
        return [i for i in self._initiatives.values() if i.is_delivered()]

    def compliant_initiatives(self) -> list[AiInitiative]:
        return [i for i in self._initiatives.values() if i.is_compliant()]

    def on_time_delivery_rate(self) -> float:
        delivered = self.delivered_initiatives()
        if not delivered:
            return 0.0
        on_time = [i for i in delivered if i.delivery_on_time]
        return round(len(on_time) / len(delivered) * 100, 1)

    def guardrail_compliance_rate(self) -> float:
        if not self._initiatives:
            return 0.0
        compliant = len(self.compliant_initiatives())
        return round(compliant / len(self._initiatives) * 100, 1)

    def add_kpi(self, kpi: ValueRealisationKpi) -> None:
        self._kpis[kpi.kpi_id] = kpi

    def get_kpi(self, kpi_id: str) -> Optional[ValueRealisationKpi]:
        return self._kpis.get(kpi_id)

    def kpis_for_initiative(self, initiative_id: str) -> list[ValueRealisationKpi]:
        return [k for k in self._kpis.values() if k.initiative_id == initiative_id]

    def achieved_kpis(self) -> list[ValueRealisationKpi]:
        return [k for k in self._kpis.values() if k.is_achieved()]

    def at_risk_kpis(self) -> list[ValueRealisationKpi]:
        return [k for k in self._kpis.values() if k.status() == KpiStatus.AT_RISK]

    def off_track_kpis(self) -> list[ValueRealisationKpi]:
        return [k for k in self._kpis.values() if k.status() == KpiStatus.OFF_TRACK]

    def overall_kpi_achievement(self) -> float:
        if not self._kpis:
            return 0.0
        return round(sum(k.achievement_pct() for k in self._kpis.values()) / len(self._kpis), 1)

    def add_monitor(self, monitor: PerformanceMonitor) -> None:
        self._monitors[monitor.monitor_id] = monitor

    def get_monitor(self, monitor_id: str) -> Optional[PerformanceMonitor]:
        return self._monitors.get(monitor_id)

    def unhealthy_services(self) -> list[PerformanceMonitor]:
        return [m for m in self._monitors.values() if m.needs_alert()]

    def programme_summary(self) -> dict:
        return {
            "programme": self.programme_name,
            "total_initiatives": len(self._initiatives),
            "active_initiatives": len(self.active_initiatives()),
            "delivered_initiatives": len(self.delivered_initiatives()),
            "on_time_delivery_rate": self.on_time_delivery_rate(),
            "guardrail_compliance_rate": self.guardrail_compliance_rate(),
            "total_kpis": len(self._kpis),
            "achieved_kpis": len(self.achieved_kpis()),
            "at_risk_kpis": len(self.at_risk_kpis()),
            "overall_kpi_achievement": self.overall_kpi_achievement(),
            "monitored_services": len(self._monitors),
            "unhealthy_services": len(self.unhealthy_services()),
        }
