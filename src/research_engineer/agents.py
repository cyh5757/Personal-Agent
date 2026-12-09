from dataclasses import dataclass
from typing import Protocol

from .events import AgentEvent
from .ontology import OntologyObject, OntologyRelation
from .policy import Signals


@dataclass(frozen=True, slots=True)
class AgentConfig:
    model: str
    timeout_seconds: float = 30
    max_attempts: int = 2
    token_budget: int = 8000

    def __post_init__(self) -> None:
        if not self.model.strip():
            raise ValueError("Model is required")
        if not 0 < self.timeout_seconds < float("inf"):
            raise ValueError("Timeout must be positive and finite")
        if self.max_attempts < 1 or self.token_budget < 1:
            raise ValueError("Attempts and token budget must be positive")


@dataclass(frozen=True, slots=True)
class ResearchContext:
    event: AgentEvent
    objects: tuple[OntologyObject, ...] = ()
    relations: tuple[OntologyRelation, ...] = ()


@dataclass(frozen=True, slots=True)
class Proposal:
    hypothesis: str
    evidence: tuple[str, ...]
    steps: tuple[str, ...]
    evaluation_metrics: tuple[str, ...]
    signals: Signals
    usage: dict[str, int] | None = None


@dataclass(frozen=True, slots=True)
class Verification:
    passed: bool
    findings: tuple[str, ...]


class MasterAgent(Protocol):
    def propose(self, context: ResearchContext) -> Proposal: ...


class Verifier(Protocol):
    def verify(self, context: ResearchContext, proposal: Proposal) -> Verification: ...
