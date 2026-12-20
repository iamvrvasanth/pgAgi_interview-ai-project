from app.models.schemas import (
    CandidateProfile,
    QuestionPlan,
)

from rag.embeddings import EmbeddingModel
from rag.vector_store import VectorStore


class InterviewRetriever:

    def __init__(self):
        print("Loading embedding model...")

        self.embedding_model = EmbeddingModel()

        print("Connecting to ChromaDB...")

        self.vector_store = VectorStore()

    def build_query(
        self,
        candidate: CandidateProfile,
        plan: QuestionPlan,
    ) -> str:

        parts = []

        if plan.topic:
            parts.append(plan.topic)

        if plan.skill and plan.skill.lower() != plan.topic.lower():
            parts.append(plan.skill)

        # Add conceptual terms for better retrieval
        topic = plan.topic.lower()

        if "transformer" in topic:
            parts.extend([
                "Transformer architecture",
                "self-attention",
                "encoder",
                "decoder",
            ])

        elif "bert" in topic:
            parts.extend([
                "BERT",
                "Transformer encoder",
                "attention",
                "pretraining",
                "fine-tuning",
            ])

        elif "nlp" in topic:
            parts.extend([
                "natural language processing",
                "text representation",
                "word embeddings",
                "sequence models",
            ])

        # Remove duplicates while preserving order
        unique_parts = []

        for part in parts:
            if part.lower() not in [
                p.lower() for p in unique_parts
            ]:
                unique_parts.append(part)

        return " ".join(unique_parts)

    def retrieve(
        self,
        candidate: CandidateProfile,
        plan: QuestionPlan,
        top_k: int = 5,
    ):

        query = self.build_query(
            candidate,
            plan,
        )

        print("\nRetrieval query:")
        print(query)

        # Convert query into embedding
        query_embedding = self.embedding_model.embed_text(query)

        # Search ChromaDB
        results = self.vector_store.search(
            query_embedding=query_embedding,
            n_results=top_k,
        )

        documents = (results.get("documents") or [[]])[0]
        metadatas = (results.get("metadatas") or [[]])[0]
        distances = (results.get("distances") or [[]])[0]

        if not documents:
            return {
                "query": query,
                "results": [],
            }

        formatted_results = []

        for document, metadata, distance in zip(
            documents,
            metadatas,
            distances,
        ):

            formatted_results.append(
                {
                    "text": document,
                    "metadata": metadata,
                    "distance": distance,
                }
            )

        return {
            "query": query,
            "results": formatted_results,
        }
