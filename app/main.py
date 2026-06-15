from fastapi import FastAPI
from opensearchpy import OpenSearch, RequestsHttpConnection
from requests_aws4auth import AWS4Auth
import boto3
import os

app = FastAPI(title="SSP AI Semantic Search")

# --- AWS SSM Integration ---
def get_ssm_parameter(name):
    """Fetches a parameter from AWS SSM Parameter Store."""
    try:
        ssm_client = boto3.client('ssm', region_name=os.environ.get("AWS_REGION", "us-east-1"))
        parameter = ssm_client.get_parameter(Name=name, WithDecryption=True)
        return parameter['Parameter']['Value']
    except Exception as e:
        print(f"Error fetching parameter {name}: {e}")
        raise

# --- AWS and OpenSearch Configuration ---
AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")
SERVICE = 'es'

try:
    OPENSEARCH_HOST = get_ssm_parameter(os.environ["OPENSEARCH_HOST_PARAM_NAME"])
except KeyError:
    OPENSEARCH_HOST = os.environ.get("OPENSEARCH_HOST")

@app.get("/", tags=["Health Check"])
async def root():
    return {"message": "SSP AI Semantic Search is running"}

@app.post("/semantic-search", tags=["Search"])
async def semantic_search(query_vector: list[float], size: int = 5):
    if not OPENSEARCH_HOST:
        return {"error": "OpenSearch host not configured"}

    try:
        credentials = boto3.Session().get_credentials()
        awsauth = AWS4Auth(credentials.access_key, credentials.secret_key, AWS_REGION, SERVICE, session_token=credentials.token)

        opensearch_client = OpenSearch(
            hosts=[{'host': OPENSEARCH_HOST, 'port': 443}],
            http_auth=awsauth,
            use_ssl=True,
            verify_certs=True,
            connection_class=RequestsHttpConnection
        )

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
        
        response = opensearch_client.search(
            index="products",
            body=search_body
        )
        return {"results": [hit['_source'] for hit in response['hits']['hits']]}
    except Exception as e:
        return {"error": str(e)}
