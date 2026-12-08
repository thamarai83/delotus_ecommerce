import math
import re

from openai import OpenAI
from rank_bm25 import BM25Okapi
from sqlalchemy import select
from dotenv import load_dotenv

from database.connection import SessionLocal
from database.models import KnowledgeDocument
from rag.ingestion import EMBEDDING_MODEL

load_dotenv()


def tokenize(text):
    return re.findall(r"\w+", text.lower())


def cosine_similarity(a, b):

    if len(a) != len(b):
        raise ValueError("Embedding dimension mismatch")

    dot = sum(x * y for x, y in zip(a, b))

    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))

    if not norm_a or not norm_b:
        return 0.0

    return dot / (norm_a * norm_b)


def hybrid_search(query, category=None, top_k=3):

    query = query.strip()

    if not query:
        return []

    with SessionLocal() as db:

        statement = select(KnowledgeDocument)

        if category:
            statement = statement.where(
                KnowledgeDocument.category == category
            )

        documents = db.scalars(statement).all()

        if not documents:
            return []

        client = OpenAI()

        query_embedding = client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=query
        ).data[0].embedding

        corpus = [
            tokenize(doc.title + " " + doc.content)
            for doc in documents
        ]

        bm25 = BM25Okapi(corpus)

        keyword_scores = bm25.get_scores(
            tokenize(query)
        )

        semantic_scores = [
            cosine_similarity(
                query_embedding,
                doc.embedding
            )
            for doc in documents
        ]

        semantic_rank = sorted(
            range(len(documents)),
            key=lambda i: semantic_scores[i],
            reverse=True
        )

        keyword_rank = sorted(
            [
                i for i in range(len(documents))
                if keyword_scores[i] > 0
            ],
            key=lambda i: keyword_scores[i],
            reverse=True
        )

        # Reciprocal Rank Fusion
        scores = {}

        for ranking in [semantic_rank, keyword_rank]:
            for rank, index in enumerate(ranking, start=1):
                scores[index] = (
                    scores.get(index, 0)
                    + 1 / (60 + rank)
                )

        ranked_indices = sorted(
            scores,
            key=scores.get,
            reverse=True
        )

        results = []

        for index in ranked_indices[:top_k]:

            doc = documents[index]

            results.append({
                "id": doc.id,
                "title": doc.title,
                "category": doc.category,
                "content": doc.content,
                "source": doc.source,
                "semantic_score": round(
                    semantic_scores[index], 4
                ),
                "hybrid_score": round(
                    scores[index], 6
                )
            })

        return results