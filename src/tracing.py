import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

TRACE_DIR = Path(__file__).resolve().parent.parent / "traces"


def save_trace(stats):
    TRACE_DIR.mkdir(parents=True, exist_ok=True)

    trace_id = str(uuid.uuid4())

    record = {
        "trace_id": trace_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        **stats
    }

    path = TRACE_DIR / f"{trace_id}.json"

    path.write_text(
        json.dumps(record, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
