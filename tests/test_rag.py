import pytest

from rag.retrieval import hybrid_search


@pytest.mark.parametrize(
    "query, category, expected_id",
    [
        ("What is your return policy?", "policy", "KB005"),
        ("What is your shipping policy?", "policy", "KB006"),
        ("How can I update my cart?", "shopping", "KB003"),
        ("How can I view my orders?", "orders", "KB004"),
        ("What are the product ingredients?", "product_safety", "KB007"),
    ]
)
def test_retrieval_accuracy(query, category, expected_id):

    results = hybrid_search(
        query=query,
        category=category,
        top_k=3
    )

    assert results, "No documents retrieved"

    assert results[0]["id"] == expected_id, (
        f"Expected {expected_id}, "
        f"but retrieved {results[0]['id']}"
    )


def test_empty_query():

    assert hybrid_search("") == []


def test_metadata_filter():

    results = hybrid_search(
        "Return and shipping information",
        category="policy"
    )

    assert results

    assert all(
        doc["category"] == "policy"
        for doc in results
    )


def test_source_metadata():

    results = hybrid_search("Return policy")

    assert results

    for doc in results:
        assert doc["id"]
        assert doc["title"]
        assert doc["source"]
        assert doc["content"]


def test_unfiltered_retrieval():

    results = hybrid_search(
        "How can I get a refund?",
        top_k=3
    )

    retrieved_ids = [doc["id"] for doc in results]

    assert "KB005" in retrieved_ids