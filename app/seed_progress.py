"""
Tiny in-process progress tracker for the seed job, polled by the Next.js
"Seed Database" button. Fine for a single-process PoC deployment; swap
for Redis/DB-backed status if this ever runs multi-worker.
"""
import threading

_lock = threading.Lock()
_state = {
    "running": False,
    "step": "idle",
    "percent": 0,
    "detail": "",
    "done": False,
    "error": None,
}


def reset():
    with _lock:
        _state.update({"running": True, "step": "starting", "percent": 0, "detail": "", "done": False, "error": None})


def update(step: str, percent: int, detail: str = ""):
    with _lock:
        _state.update({"running": True, "step": step, "percent": percent, "detail": detail})


def finish(detail: str = "Seed complete"):
    with _lock:
        _state.update({"running": False, "step": "done", "percent": 100, "detail": detail, "done": True})


def fail(error: str):
    with _lock:
        _state.update({"running": False, "step": "error", "error": error})


def snapshot() -> dict:
    with _lock:
        return dict(_state)
