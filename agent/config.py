"""Configuration loaded from environment variables / a local .env file."""
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_dotenv(ROOT / ".env")


@dataclass
class Config:
    # QGenie is the only supported LLM for now.
    qgenie_api_key: str = os.getenv("QGENIE_API_KEY", "")
    qgenie_endpoint: str = os.getenv("QGENIE_API_ENDPOINT", "")  # empty = SDK default
    qgenie_model: str = os.getenv("QGENIE_MODEL", "")  # empty = "Pro"
    qgenie_fallback_model: str = os.getenv("QGENIE_FALLBACK_MODEL", "")
    llm_max_tokens: int = int(os.getenv("LLM_MAX_TOKENS", "32000"))  # Pro reasoning eats budget first
    skill_file: Path = ROOT / "skills" / "cp_skill.md"
    history_file: Path = ROOT / "state" / "history.jsonl"
    ca_bundle: str = os.getenv("CA_BUNDLE", "")  # empty = build certifi + Windows trust bundle
    llm_timeout: int = int(os.getenv("LLM_TIMEOUT", "180"))

    max_attempts: int = int(os.getenv("MAX_ATTEMPTS", "4"))
    run_timeout: float = float(os.getenv("RUN_TIMEOUT", "5"))

    tips_repo_readme_url: str = os.getenv(
        "TIPS_README_URL",
        "https://raw.githubusercontent.com/Jasjot784/Coding/main/README.md",
    )
    tips_refresh_days: int = int(os.getenv("TIPS_REFRESH_DAYS", "7"))
    tips_file: Path = ROOT / "tips" / "tips.md"
    tips_remote_cache: Path = ROOT / "tips" / "remote_readme.md"
    solutions_dir: Path = ROOT / "solutions"
    work_dir: Path = ROOT / ".work"
    # Executables are built/run here. Defaults to the local temp dir because
    # network shares (e.g. Z:) often block executing binaries (Access denied).
    build_dir: Path = Path(os.getenv("BUILD_DIR", str(Path(tempfile.gettempdir()) / "adv-cod-agent")))


CONFIG = Config()
