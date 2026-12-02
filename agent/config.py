"""Configuration loaded from environment variables / a local .env file."""
import json
import os
import tempfile
from dataclasses import dataclass, field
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
    # OpenAI-compatible chat-completions endpoint (works for most internal gateways,
    # OpenAI, Ollama (/v1), vLLM, LiteLLM, etc.)
    llm_base_url: str = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    llm_model: str = os.getenv("LLM_MODEL", "qwen2.5-coder")
    llm_extra_headers: dict = field(
        default_factory=lambda: json.loads(os.getenv("LLM_EXTRA_HEADERS", "{}"))
    )
    llm_verify_ssl: bool = os.getenv("LLM_VERIFY_SSL", "1") != "0"
    llm_timeout: int = int(os.getenv("LLM_TIMEOUT", "300"))

    max_attempts: int = int(os.getenv("MAX_ATTEMPTS", "4"))
    run_timeout: float = float(os.getenv("RUN_TIMEOUT", "5"))

    tips_repo_readme_url: str = os.getenv(
        "TIPS_README_URL",
        "https://raw.githubusercontent.com/Jasjot784/Coding/main/README.md",
    )
    tips_file: Path = ROOT / "tips" / "tips.md"
    tips_remote_cache: Path = ROOT / "tips" / "remote_readme.md"
    solutions_dir: Path = ROOT / "solutions"
    work_dir: Path = ROOT / ".work"
    # Executables are built/run here. Defaults to the local temp dir because
    # network shares (e.g. Z:) often block executing binaries (Access denied).
    build_dir: Path = Path(os.getenv("BUILD_DIR", str(Path(tempfile.gettempdir()) / "adv-cod-agent")))


CONFIG = Config()
