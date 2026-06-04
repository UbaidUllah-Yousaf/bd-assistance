from pinecone import Pinecone, ServerlessSpec

from app.config import settings

_index = None


def get_pinecone_index():
    global _index
    if _index is not None:
        return _index

    if not settings.pinecone_api_key:
        raise RuntimeError("PINECONE_API_KEY is not configured")

    pc = Pinecone(api_key=settings.pinecone_api_key)
    existing = {idx.name for idx in pc.list_indexes()}

    if settings.pinecone_index_name not in existing:
        pc.create_index(
            name=settings.pinecone_index_name,
            dimension=settings.embedding_dimension,
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1"),
        )

    _index = pc.Index(settings.pinecone_index_name)
    return _index


def upsert_vector(
    vector_id: str,
    embedding: list[float],
    metadata: dict,
) -> None:
    index = get_pinecone_index()
    index.upsert(
        vectors=[{"id": vector_id, "values": embedding, "metadata": metadata}],
        namespace=settings.pinecone_namespace,
    )


def delete_vector(vector_id: str) -> None:
    index = get_pinecone_index()
    index.delete(ids=[vector_id], namespace=settings.pinecone_namespace)


def query_vectors(embedding: list[float], top_k: int) -> list[dict]:
    index = get_pinecone_index()
    result = index.query(
        vector=embedding,
        top_k=top_k,
        include_metadata=True,
        namespace=settings.pinecone_namespace,
    )
    return result.get("matches", [])
