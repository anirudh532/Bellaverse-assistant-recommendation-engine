import threading
from fastapi import APIRouter

from app.schemas import SeedStatusOut
from app import seed_progress

router = APIRouter(prefix="/seed", tags=["Seed Data"])


def _run_seed_in_background():
    from app.seed.generate import run_seed
    try:
        run_seed()
    except Exception as exc:  # pragma: no cover
        seed_progress.fail(str(exc))


@router.post("/run", response_model=SeedStatusOut)
def run_seed_endpoint():
    current = seed_progress.snapshot()
    if current["running"]:
        return current
    seed_progress.reset()
    thread = threading.Thread(target=_run_seed_in_background, daemon=True)
    thread.start()
    return seed_progress.snapshot()


@router.get("/status", response_model=SeedStatusOut)
def seed_status():
    return seed_progress.snapshot()
