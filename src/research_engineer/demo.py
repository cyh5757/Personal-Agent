import argparse
import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from .agents import Proposal, ResearchContext, Verification
from .events import AgentEvent, EventType
from .ontology import ObjectType, OntologyObject, OntologyRelation
from .policy import PriorityPolicy, Signals
from .workflow import ResearchWorkflow


class DemoMaster:
    def propose(self, context: ResearchContext) -> Proposal:
        project, paper = context.objects
        return Proposal(
            hypothesis=f"{paper.name} may reduce inference latency for {project.name}",
            evidence=(context.event.payload["paper_id"], project.properties["baseline_id"]),
            steps=(
                "Measure the unchanged baseline on the fixed validation split",
                "Change attention window size only and repeat with the same inputs",
                "Compare p95 latency and Dice over three runs",
            ),
            evaluation_metrics=("p95 latency", "Dice"),
            signals=Signals(0.95, 0.85, 0.70, 0.90, 0.75),
        )


class DemoVerifier:
    def verify(self, context: ResearchContext, proposal: Proposal) -> Verification:
        project, paper = context.objects
        expected = {paper.properties["paper_id"], project.properties["baseline_id"]}
        passed = expected.issubset(proposal.evidence) and bool(proposal.evaluation_metrics)
        finding = "Fixture evidence IDs and metrics present" if passed else "Missing evidence or metrics"
        return Verification(passed, (finding,))


def demo_context() -> ResearchContext:
    project = OntologyObject(
        ObjectType.PROJECT, "Segmentation demo",
        {"baseline_id": "demo:baseline-v1"},
        object_id=uuid5(NAMESPACE_URL, "demo:segmentation-project"),
    )
    paper = OntologyObject(
        ObjectType.PAPER, "Local attention window (synthetic)",
        {"paper_id": "demo:local-attention"},
    )
    event = AgentEvent(
        EventType.PAPER_PUBLISHED, "synthetic_fixture", project_id=project.object_id,
        payload={"paper_id": paper.properties["paper_id"]},
    )
    return ResearchContext(event, (project, paper), (OntologyRelation(project, paper, "references"),))


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the local research workflow fixture")
    parser.add_argument("--database", type=Path, default=Path("research-demo.sqlite3"))
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("ingest")
    review = commands.add_parser("review")
    review.add_argument("id", type=int)
    review.add_argument("decision", choices=["approve", "reject"])
    args = parser.parse_args()

    workflow = ResearchWorkflow(args.database, DemoMaster(), DemoVerifier(), PriorityPolicy())
    try:
        if args.command == "ingest":
            print(json.dumps(workflow.process(demo_context()), indent=2, ensure_ascii=False))
        else:
            print(workflow.review(args.id, approve=args.decision == "approve"))
    except ValueError as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
