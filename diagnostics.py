"""Local investigation logs. Independent of the astronomical profile and epoch."""
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import time
import uuid


def _emit(record):
    row = json.dumps(record, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    try:
        directory = Path(os.environ.get("ARYABHATIYA_LOG_DIR") or ".aryabhatiya/logs")
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        path = directory / (record["utc"][:10] + ".jsonl")
        with open(path, "a", encoding="utf-8", opener=lambda p, f: os.open(p, f, 0o600)) as f:
            f.write(row + "\n")
    except OSError as exc:
        print("Diagnostic file unavailable:", exc, file=sys.stderr)
        print(row, file=sys.stderr)


@contextmanager
def investigation(operation, **inputs):
    """Record start, caller-supplied checkpoints, and outcome, including failures."""
    run = uuid.uuid4().hex
    start = time.monotonic()

    def event(stage, **detail):
        _emit(dict(schema=1, run=run, operation=operation, stage=stage,
                   utc=datetime.now(timezone.utc).isoformat(),
                   elapsed_ms=round(1000*(time.monotonic()-start), 3), data=detail))

    event("start", **inputs)
    try:
        yield event
    except BaseException as exc:
        if isinstance(exc, SystemExit) and exc.code in (0, None):
            event("complete")
        else:
            event("error", kind=type(exc).__name__, message=str(exc))
        raise
    else:
        event("complete")
