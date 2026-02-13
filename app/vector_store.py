from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any
import uuid
from app.config import get_settings

settings = get_settings()


class VectorStore:
    def __init__(self):
        self.client = QdrantClient(
            url=settings.qdrant_url,
            api_key=settings.qdrant_api_key if settings.qdrant_api_key else None
        )
        self.collection_name = settings.vector_collection_name
        self.model = SentenceTransformer(settings.embedding_model)
        self._ensure_collection()

    def _ensure_collection(self):
        """Create collection if it doesn't exist"""
        collections = self.client.get_collections().collections
        collection_names = [col.name for col in collections]

        if self.collection_name not in collection_names:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=settings.vector_dimension,
                    distance=Distance.COSINE
                )
            )

    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for text"""
        embedding = self.model.encode(text)
        return embedding.tolist()

    def add_resume(self, resume_id: str, resume_text: str, metadata: Dict[str, Any]) -> str:
        """Add resume to vector store"""
        embedding = self.embed_text(resume_text)

        point_id = str(uuid.uuid4())

        self.client.upsert(
            collection_name=self.collection_name,
            points=[
                PointStruct(
                    id=point_id,
                    vector=embedding,
                    payload={
                        "resume_id": resume_id,
                        "text": resume_text[:1000],  # Store first 1000 chars
                        **metadata
                    }
                )
            ]
        )

        return point_id

    def search_similar_resumes(
        self,
        query_text: str,
        limit: int = 10,
        score_threshold: float = 0.5
    ) -> List[Dict[str, Any]]:
        """Search for similar resumes based on query text"""
        query_embedding = self.embed_text(query_text)

        search_result = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_embedding,
            limit=limit,
            score_threshold=score_threshold
        )

        results = []
        for hit in search_result:
            results.append({
                "id": hit.id,
                "score": hit.score,
                "resume_id": hit.payload.get("resume_id"),
                "metadata": hit.payload
            })

        return results

    def delete_resume(self, point_id: str):
        """Delete resume from vector store"""
        self.client.delete(
            collection_name=self.collection_name,
            points_selector=[point_id]
        )

    def get_collection_info(self) -> Dict[str, Any]:
        """Get information about the collection"""
        return self.client.get_collection(self.collection_name)


# Singleton instance
_vector_store = None


def get_vector_store() -> VectorStore:
    """Get or create vector store instance"""
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store
