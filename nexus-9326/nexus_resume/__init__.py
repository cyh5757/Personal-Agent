"""NEXUS Resume. Read-only field evidence, human-owned decisions."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
V3 = ROOT / "xai_agent_workspace_v3"
sys.path.insert(0, str(V3))
EXAMPLES = V3 / "projects/tuning/examples"
FIXTURES = ROOT / "fixtures/9326"
