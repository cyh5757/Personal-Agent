import argparse
import json
from pathlib import Path
from uuid import UUID

from .repository import NexusRepository
from .schema import load_event
from .vault import export_vault


def main() -> None:
    parser = argparse.ArgumentParser(description="R&D Nexus local benchmark replay")
    parser.add_argument("--database", type=Path, default=Path("nexus.sqlite3"))
    commands = parser.add_subparsers(dest="command", required=True)
    replay = commands.add_parser("replay", help="Apply events from a local JSON array")
    replay.add_argument("events_file", type=Path)
    history = commands.add_parser("history", help="Read a project's event and snapshot history")
    history.add_argument("project_id", type=UUID)
    vault = commands.add_parser("export-vault", help="Create a new vault of linked Markdown notes")
    vault.add_argument("project_id", type=UUID)
    vault.add_argument("directory", type=Path)
    args = parser.parse_args()

    try:
        repository = NexusRepository(args.database)
        if args.command == "replay":
            data = json.loads(args.events_file.read_text(encoding="utf-8"))
            if not isinstance(data, list) or any(not isinstance(item, dict) for item in data):
                raise ValueError("The replay file must contain a JSON array of events")
            events = [load_event(item) for item in data]
            for event in events:
                print(json.dumps(repository.apply(event)))
            return

        records = repository.history(args.project_id)
        if args.command == "export-vault":
            count = export_vault(records, args.directory)
            print(json.dumps({"notes": count, "directory": str(args.directory)}))
        else:
            print(json.dumps(records, indent=2))
    except (ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
