import json
import hashlib

from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

from database.connection import SessionLocal
from database.models import KnowledgeDocument

load_dotenv()

EMBEDDING_MODEL = "text-embedding-3-small"

KNOWLEDGE_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "knowledge_base.json"
)


def ingest_documents():

    client = OpenAI()

    documents = json.loads(
        KNOWLEDGE_PATH.read_text(encoding="utf-8")
    )

    with SessionLocal.begin() as db:

        for document in documents:

            text = (
                document["title"] + "\n"
                + document["content"]
            )

            content_hash = hashlib.sha256(
                (EMBEDDING_MODEL + text).encode("utf-8")
            ).hexdigest()

            existing = db.get(
                KnowledgeDocument,
                document["id"]
            )

            if existing and existing.content_hash == content_hash:
                existing.category = document["category"]
                existing.source = document["source"]
                print("Skipped embedding:", document["title"])
                continue

            response = client.embeddings.create(
                model=EMBEDDING_MODEL,
                input=text
            )

            embedding = response.data[0].embedding

            db.merge(
                KnowledgeDocument(
                    id=document["id"],
                    category=document["category"],
                    title=document["title"],
                    content=document["content"],
                    source=document["source"],
                    embedding=embedding,
                    content_hash=content_hash
                )
            )

            print("Ingested:", document["title"])

    print("Knowledge base ingestion completed")


if __name__ == "__main__":
    ingest_documents()