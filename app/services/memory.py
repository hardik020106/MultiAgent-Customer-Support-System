import hashlib,json,time
from functools import lru_cache
from app.config import settings
DIM = 1024 # Dimension of the embedding vector, must match the model's output dimension

@lru_cache(maxsize=1)
def client():
    from pinecone import Pinecone
    if not settings.pinecone_api_key:
        raise RuntimeError("Pinecone API key is not set. Please set the PINECONE_API_KEY environment variable.")
    return Pinecone(api_key=settings.pinecone_api_key,environment=settings.pinecone_cloud,region=settings.pinecone_region)

def ensure_index():
    from pinecone import ServerlessSpec
    pc = client()
    if settings.pinecone_index not in pc.list_indexes().names():
        pc.create_index(settings.pinecone_index, dimension=DIM, metric="cosine",
                        spec=ServerlessSpec(cloud=settings.pinecone_cloud, region=settings.pinecone_region))
        time.sleep(5)  # Wait for the index to be created

    for _ in range(60):  # Wait for up to 10 minutes for the index to be ready
        info = pc.describe_index(settings.pinecone_index)
        if info.dimension!=DIM:
            raise RuntimeError(f"Index dimension mismatch: expected {DIM}, got {info.dimension}")
        if info.status.ready:
            return pc.Index(settings.pinecone_index)
        time.sleep(2)
    raise RuntimeError(f"Index {settings.pinecone_index} is not ready after waiting for 120 seconds.")


@lru_cache(maxsize=1)
def index():
    return ensure_index()

def embedding(text):
    from app.services.aws_client import bedrock_runtime_client
    body = json.dumps({'inputText':text,'dimensions':DIM,'normalize':True})
    r = bedrock_runtime_client().invoke_model(modelId=settings.bedrock_embed_model,body=body)
    vector = json.loads(r['body'].read())['embedding']
    if len(vector)!=DIM:
        raise RuntimeError(f"Embedding dimension mismatch: expected {DIM}, got {len(vector)}")
    return vector

def seed_policies(docs):
    idx = index()
    for doc in docs:
        content = f"{doc['title']}\n{doc['body']}"
        idx.upsert(vectors=[{"id":doc['id'],"values":embedding(content),"metadata":{"text":content,'title':doc['title']}}],namespace='company-policy')
    return {'indexed':len(docs),'namespace':'company-policy'}

def search_policies(question,top_k=4):
    result = index().query(vector=embedding(question),top_k=top_k,namespace='company-policy',include_metadata=True)
    return [m.metadata['text'] for m in result.matches if m.metadata and m.metadata.get('text')]

def upsert_fact(thread_id,key,value):
    text = f"{key}:{value}"
    idx = index()
    fact_id = hashlib.sha256(f"{thread_id}:{key}".encode()).hexdigest()
    idx.upsert(vectors=[{"id":fact_id,"values":embedding(text),"metadata":{"thread_id":thread_id,"key":key,"text":text}}],namespace='customer-memory')
    return {'upserted':1,'namespace':'customer-memory'}

def search_memories(thread_id,question,top_k=4):
    result = index().query(vector=embedding(question),top_k=top_k,namespace='customer-memory',include_metadata=True,filter={"thread_id":{"$eq":thread_id}})
    return [m.metadata['text'] for m in result.matches if m.metadata and m.metadata.get('text')]
