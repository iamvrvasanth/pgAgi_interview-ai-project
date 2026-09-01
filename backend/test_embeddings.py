from sentence_transformers import util

from rag.embeddings import EmbeddingModel


embedding_model = EmbeddingModel()


text_1 = "What is supervised learning?"
text_2 = "How does a model learn from labeled training data?"
text_3 = "How does a database store records?"


embedding_1 = embedding_model.embed_text(text_1)
embedding_2 = embedding_model.embed_text(text_2)
embedding_3 = embedding_model.embed_text(text_3)


similarity_12 = util.cos_sim(
    embedding_1,
    embedding_2,
)

similarity_13 = util.cos_sim(
    embedding_1,
    embedding_3,
)


print("Embedding dimensions:", len(embedding_1))

print(
    "Similarity: supervised learning ↔ labeled training:",
    similarity_12.item(),
)

print(
    "Similarity: supervised learning ↔ database:",
    similarity_13.item(),
)