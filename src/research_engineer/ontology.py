from dataclasses import dataclass, field
from enum import StrEnum, auto
from typing import Any
from uuid import UUID, uuid4


class ObjectType(StrEnum):
    USER = auto()
    GOAL = auto()
    PROJECT = auto()
    MODEL = auto()
    DATASET = auto()
    PAPER = auto()
    HYPOTHESIS = auto()
    EXPERIMENT = auto()
    TASK = auto()
    EVENT = auto()
    DECISION = auto()
    OPPORTUNITY = auto()


@dataclass(frozen=True, slots=True)
class OntologyObject:
    kind: ObjectType
    name: str
    properties: dict[str, Any] = field(default_factory=dict)
    object_id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        object.__setattr__(self, "kind", ObjectType(self.kind))
        if not self.name.strip():
            raise ValueError("Object name is required")


RELATION_TYPES = {
    "pursues": {(ObjectType.USER, ObjectType.GOAL)},
    "drives": {(ObjectType.GOAL, ObjectType.PROJECT)},
    "uses": {(ObjectType.PROJECT, ObjectType.MODEL), (ObjectType.PROJECT, ObjectType.DATASET)},
    "references": {(ObjectType.PROJECT, ObjectType.PAPER)},
    "supports": {(ObjectType.PAPER, ObjectType.HYPOTHESIS)},
    "tested_by": {(ObjectType.HYPOTHESIS, ObjectType.EXPERIMENT)},
    "informs": {(ObjectType.EXPERIMENT, ObjectType.DECISION)},
    "requires": {(ObjectType.EXPERIMENT, ObjectType.TASK)},
}


@dataclass(frozen=True, slots=True)
class OntologyRelation:
    source: OntologyObject
    target: OntologyObject
    relation_type: str

    def __post_init__(self) -> None:
        if (self.source.kind, self.target.kind) not in RELATION_TYPES.get(self.relation_type, ()):
            raise ValueError(f"Invalid endpoints for relation {self.relation_type!r}")
