import pytest
from unittest.mock import patch, MagicMock
from app.services.search_service import SemanticSearchService

class DummySettings:
    AWS_REGION = "us-east-1"
    OPENSEARCH_HOST = "test-host"
    SERVICE = 'es'

@pytest.fixture
def mock_opensearch_client():
    with patch("app.services.search_service.get_opensearch_client") as mock_get_client:
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        yield mock_client

@pytest.fixture
def search_service(mock_opensearch_client):
    with patch("app.services.search_service.settings", DummySettings()):
        return SemanticSearchService()

@pytest.mark.asyncio
async def test_semantic_search_success(search_service, mock_opensearch_client):
    # Setup
    mock_opensearch_client.search.return_value = {
        'hits': {
            'hits': [
                {'_source': {'id': 'vec_1', 'name': 'Vector Product 1'}},
            ]
        }
    }
    query_vector = [0.1, 0.2, 0.3]

    # Execute
    results = await search_service.semantic_search(query_vector, size=1)

    # Assert
    assert len(results) == 1
    assert results[0]['name'] == 'Vector Product 1'
    mock_opensearch_client.search.assert_called_once()
    
    call_args = mock_opensearch_client.search.call_args[1]
    assert call_args['index'] == 'products'
    assert call_args['body']['query']['knn']['product_vector']['vector'] == query_vector
