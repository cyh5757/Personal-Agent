from dataclasses import dataclass, fields
from datetime import datetime, timezone
from math import isfinite
from typing import Any
from uuid import UUID

from ..events import AgentEvent, EventType


def require_text(value: str, name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a nonempty string")


def utc_timestamp(value: str) -> str:
    require_text(value, "timestamp")
    parsed = datetime.fromisoformat(value)
    if parsed.utcoffset() is None:
        raise ValueError("Timestamps must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat(timespec="microseconds")


def require_latency(value: float) -> None:
    if type(value) not in (int, float) or value <= 0 or not isfinite(value):
        raise ValueError("latency_ms must be positive and finite")


@dataclass(frozen=True)
class BenchmarkConditions:
    model_version: str
    dataset_version: str
    hardware: str
    batch_size: int
    input_size: str
    precision: str
    protocol: str

    def __post_init__(self) -> None:
        for field in fields(self):
            if field.name != "batch_size":
                require_text(getattr(self, field.name), field.name)
        if type(self.batch_size) is not int or self.batch_size < 1:
            raise ValueError("batch_size must be a positive integer")


@dataclass(frozen=True)
class ProjectRegistration:
    project_name: str
    goal: str

    def __post_init__(self) -> None:
        require_text(self.project_name, "project_name")
        require_text(self.goal, "goal")


@dataclass(frozen=True)
class LatencyTarget:
    latency_ms: float
    conditions: BenchmarkConditions

    def __post_init__(self) -> None:
        require_latency(self.latency_ms)
        if not isinstance(self.conditions, BenchmarkConditions):
            raise ValueError("A benchmark conditions object is required")


@dataclass(frozen=True)
class LatencyMeasurement(LatencyTarget):
    experiment_id: str
    commit_hash: str
    observed_at: str
    supersedes_id: str | None = None

    def __post_init__(self) -> None:
        super().__post_init__()
        require_text(self.experiment_id, "experiment_id")
        require_text(self.commit_hash, "commit_hash")
        object.__setattr__(self, "observed_at", utc_timestamp(self.observed_at))
        if self.supersedes_id is not None:
            require_text(self.supersedes_id, "supersedes_id")
            object.__setattr__(self, "supersedes_id", str(UUID(self.supersedes_id)))


PAYLOAD_TYPES = {
    EventType.PROJECT_REGISTERED: ProjectRegistration,
    EventType.LATENCY_TARGET_SET: LatencyTarget,
    EventType.LATENCY_MEASURED: LatencyMeasurement,
}


def parse_payload(event: AgentEvent) -> ProjectRegistration | LatencyTarget | LatencyMeasurement:
    payload_type = PAYLOAD_TYPES.get(event.event_type)
    if payload_type is None:
        raise ValueError(f"Unsupported Nexus event {event.event_type}")
    if not isinstance(event.event_id, UUID) or not isinstance(event.project_id, UUID):
        raise ValueError("Nexus event and project IDs must be UUIDs")
    try:
        values = dict(event.payload)
        if "conditions" in values:
            values["conditions"] = BenchmarkConditions(**values["conditions"])
        return payload_type(**values)
    except (TypeError, OverflowError) as error:
        raise ValueError(f"Invalid {event.event_type} payload: {error}") from error


def load_event(data: dict[str, Any]) -> AgentEvent:
    try:
        return AgentEvent(
            **{
                **data,
                "event_id": UUID(data["event_id"]),
                "project_id": UUID(data["project_id"]),
                "created_at": datetime.fromisoformat(utc_timestamp(data["created_at"])),
            },
        )
    except (KeyError, AttributeError, TypeError) as error:
        raise ValueError(f"Invalid event envelope: {error}") from error
