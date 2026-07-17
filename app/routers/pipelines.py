"""
Serves the "behind the scenes" pipeline diagrams (Mermaid) from the backend,
so the frontend renders the actual, current system flow rather than a
hardcoded copy that can drift.
"""
from fastapi import APIRouter, HTTPException
from typing import List

from app.schemas import PipelineOut
from app.pipelines import list_pipelines, get_pipeline

router = APIRouter(prefix="/pipelines", tags=["Pipelines"])


@router.get("", response_model=List[PipelineOut])
def get_all_pipelines():
    return list_pipelines()


@router.get("/{key}", response_model=PipelineOut)
def get_one_pipeline(key: str):
    p = get_pipeline(key)
    if not p:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    return p
