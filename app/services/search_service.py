from ..core.opensearch_client import get_opensearch_client
import logging

logger = logging.getLogger("ssp-ai-semantic-search")

class SemanticSearchService:
    def __init__(self):
        self.client = get_opensearch_client()

    async def semantic_search(self, query_vector: list[float], size: int = 5):
        search_body = {
            "size": size,
            "query": {
                "knn": {
                    "product_vector": {
                        "vector": query_vector,
                        "k": size
                    }
                }
            }
        }
        try:
            logger.info(f"Performing k-NN search")
            response = self.client.search(
                index="products",
                body=search_body
            )
            return [hit['_source'] for hit in response['hits']['hits']]
        except Exception as e:
            logger.error(f"Semantic search failed: {e}")
            raise
