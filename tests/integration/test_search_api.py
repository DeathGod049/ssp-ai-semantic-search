import pytest
from unittest.mock import patch, AsyncMock
from app.services.search_service import SemanticSearchService

def test_semantic_search_api(client):
    with patch.object(SemanticSearchService, 'semantic_search', new_callable=AsyncMock) as mock_search:
        mock_search.return_value = [{"id": "vec_prod_1", "name": "Vector Search Result"}]
        
        request_body = {
            "query_vector": [0.5, 0.5, 0.5],
            "size": 1
        }
        
        response = client.post("/api/v1/semantic-search", json=request_body)
        
        assert response.status_code == 200
        assert response.json() == [{"id": "vec_prod_1", "name": "Vector Search Result"}]
        mock_search.assert_called_once_with([0.5, 0.5, 0.5], 1)

def test_health_check(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "SSP AI Semantic Search is running"}
