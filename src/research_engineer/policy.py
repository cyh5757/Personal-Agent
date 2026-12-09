from dataclasses import dataclass, fields
from enum import StrEnum, auto
from typing import Protocol


class Outcome(StrEnum):
    REJECT = auto()
    SILENT = auto()
    BATCH = auto()
    APPROVAL = auto()
    NOTIFY = auto()
    PROPOSE_ACTION = auto()


@dataclass(frozen=True, slots=True)
class PolicyConfig:
    silent_below: float = 0.40
    batch_below: float = 0.65
    propose_at: float = 0.80

    def __post_init__(self) -> None:
        if not 0 <= self.silent_below <= self.batch_below <= self.propose_at <= 1:
            raise ValueError("Policy thresholds must be ordered and between 0 and 1")


@dataclass(frozen=True, slots=True)
class Signals:
    relevance: float
    impact: float
    urgency: float
    novelty: float
    confidence: float

    def __post_init__(self) -> None:
        for signal in fields(self):
            if not 0 <= getattr(self, signal.name) <= 1:
                raise ValueError(f"{signal.name} must be between 0 and 1")


@dataclass(frozen=True, slots=True)
class Decision:
    outcome: Outcome
    score: float


class Policy(Protocol):
    def evaluate(
        self, signals: Signals, *, duplicate: bool = False,
        requires_approval: bool = False, prohibited: bool = False,
    ) -> Decision: ...


@dataclass(frozen=True, slots=True)
class PriorityPolicy:
    config: PolicyConfig = PolicyConfig()

    def evaluate(
        self, signals: Signals, *, duplicate: bool = False,
        requires_approval: bool = False, prohibited: bool = False,
    ) -> Decision:
        score = round(
            0.30 * signals.relevance + 0.25 * signals.impact + 0.20 * signals.urgency
            + 0.15 * signals.novelty + 0.10 * signals.confidence,
            12,
        )
        if prohibited:
            return Decision(Outcome.REJECT, score)
        if duplicate or score < self.config.silent_below:
            return Decision(Outcome.SILENT, score)
        if score < self.config.batch_below:
            return Decision(Outcome.BATCH, score)
        if requires_approval:
            return Decision(Outcome.APPROVAL, score)
        if score < self.config.propose_at:
            return Decision(Outcome.NOTIFY, score)
        return Decision(Outcome.PROPOSE_ACTION, score)
