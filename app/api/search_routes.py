from fastapi import APIRouter, HTTPException
from ..services.search_service import SemanticSearchService
from typing import List
from pydantic import BaseModel

router = APIRouter()
search_service = SemanticSearchService()

class SemanticSearchRequest(BaseModel):
    query_vector: List[float]
    size: int = 5

@router.post("/semantic-search", tags=["Search"])
async def semantic_search(request: SemanticSearchRequest):
    try:
        return await search_service.semantic_search(request.query_vector, request.size)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
