from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum, auto
from typing import Any
from uuid import UUID, uuid4


class EventType(StrEnum):
    PROJECT_REGISTERED = auto()
    LATENCY_TARGET_SET = auto()
    LATENCY_MEASURED = auto()
    PAPER_PUBLISHED = auto()
    REPOSITORY_UPDATED = auto()
    EXPERIMENT_COMPLETED = auto()
    EXPERIMENT_FAILED = auto()
    PROJECT_STALLED = auto()
    DEADLINE_APPROACHING = auto()
    OPPORTUNITY_FOUND = auto()
    USER_FEEDBACK = auto()
    USER_REQUEST = auto()


@dataclass(frozen=True, slots=True)
class AgentEvent:
    event_type: EventType
    source: str
    project_id: UUID | None = None
    payload: dict[str, Any] = field(default_factory=dict)
    original_instruction: str | None = None
    event_id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        object.__setattr__(self, "event_type", EventType(self.event_type))
        if not self.source.strip():
            raise ValueError("Event source is required")
        if self.created_at.utcoffset() is None:
            raise ValueError("Event timestamp must include a timezone")
