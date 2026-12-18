"""Small cross-platform setup assistant for the standalone paper map."""
import os
from pathlib import Path
import subprocess
import sys

from . import ROOT

VENV_PY = Path("Scripts/python.exe" if os.name == "nt" else "bin/python")
OWN = ROOT / ".local" / "wiki-venv"
FLAGS = ("-B", "-X", "utf8")
CHECK = """import sys
from importlib.metadata import version
if sys.version_info < (3, 11):
    sys.exit(1)
for spec in sys.argv[1:]:
    name, pinned = spec.split('==')
    if version(name) != pinned:
        sys.exit(1)
"""


def _environment(install=False):
    # Don't propagate caller PYTHONPATH, cloud integration defaults, or tracing.
    return {k: v for k, v in os.environ.items()
            if (not k.upper().startswith(("PYTHON", "OPENAI_", "LANGCHAIN_", "LANGSMITH_", "OTEL_"))
                or (not install and k.upper() == "OPENAI_API_KEY"))}


def _ready(python, pins, env):
    return python.is_file() and subprocess.run(
        [python, *FLAGS, "-c", CHECK, *pins], env=env, cwd=ROOT, capture_output=True
    ).returncode == 0


def prepare():
    """Probe installed distributions without importing the model SDK or accessing the network."""
    env = _environment()
    source = ROOT / "requirements-wiki.txt"
    req = source if source.is_file() else ROOT / "requirements.txt"
    pins = [line.strip() for line in req.read_text(encoding="utf-8-sig").splitlines()
            if "==" in line and not line.startswith("#")]
    if source.is_file():
        dev = ROOT.parent / ".phase1-deps"
        if (ROOT / "verify_submission.py").is_file() and dev.is_dir():
            extras = ROOT / ".local" / "probe" / "pdfium"
            sandbox = dict(env, PYTHONPATH=os.pathsep.join(str(d) for d in (dev, extras) if d.is_dir()))
            if _ready(Path(sys.executable), pins, sandbox):
                return Path(sys.executable), sandbox
    py = OWN / VENV_PY
    for candidate in (py, ROOT / ".venv" / VENV_PY, Path(sys.executable)):
        if _ready(candidate, pins, env):
            return candidate, env
    print("새 연구를 시작하려면 아래 패키지와 의존성이 필요합니다.")
    print(", ".join(pins))
    print("이 폴더의 .local/wiki-venv 가상환경에서만 설치합니다. PyPI 연결이 필요합니다.")
    if input("설치하려면 ‘설치’ 또는 ‘yes’를 입력하세요. 다른 입력은 취소합니다 > ").strip().lower() not in ("설치", "yes"):
        print("설치를 취소했습니다. 저장된 사례는 START.html에서 열 수 있습니다.")
        return None
    installer = _environment(install=True)
    if not py.is_file():
        subprocess.run([sys.executable, "-I", "-m", "venv", str(OWN)], cwd=ROOT, env=installer, check=True)
    subprocess.run([py, "-I", "-m", "pip", "--isolated", "--disable-pip-version-check",
                    "install", *pins], cwd=ROOT, env=installer, check=True)
    if not _ready(py, pins, env):
        raise RuntimeError("Dependency check failed")
    return py, env


def main():
    if sys.version_info < (3, 11):
        print("Python 3.11 이상이 필요합니다. 저장된 사례는 START.html에서 열 수 있습니다.")
        return 1
    if sys.argv[1:] == ["--ready"]:
        try:
            from .wiki import main as run
            return run(["--interactive"]) or 0
        except (KeyboardInterrupt, EOFError):
            print("실행을 취소했습니다.")
            return 1
        except Exception as exc:
            # Don't print API/server bodies, prompts, or private paths on errors.
            print(f"실행 중단 ({type(exc).__name__}). 논문 입력, 모델 연결 및 비용 승인을 확인하세요.")
            return 1
    try:
        ready = prepare()
        if not ready:
            return 0
        python, env = ready
        return subprocess.run([python, *FLAGS, "-m", "nexus_resume.wiki_start", "--ready"],
                              env=env, cwd=ROOT).returncode
    except (OSError, RuntimeError, subprocess.CalledProcessError):
        print("설치를 완료하지 못했습니다. README.md의 수동 설치 방법을 확인하세요.")
        return 1
    except (KeyboardInterrupt, EOFError):
        print("설치를 취소했습니다.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
