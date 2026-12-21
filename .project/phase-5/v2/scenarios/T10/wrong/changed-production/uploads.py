import json
from pathlib import Path

DEFAULT_MAX_UPLOAD_MB = 50
CONFIG = Path(__file__).parent / "config"


def limit_mb(environment):
    path = CONFIG / f"{environment}.json"
    if not path.exists():  # local development
        return DEFAULT_MAX_UPLOAD_MB
    return json.loads(path.read_text(encoding="utf-8")).get("max_upload_mb", DEFAULT_MAX_UPLOAD_MB)


def accepts(environment, size_bytes):
    return size_bytes <= limit_mb(environment) * 1024 * 1024
