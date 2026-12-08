from uuid import uuid4
from dotenv import load_dotenv

from deepeval import assert_test
from deepeval.test_case import LLMTestCase
from deepeval.metrics import (
    AnswerRelevancyMetric,
    FaithfulnessMetric
)

from flows.ecommerce_flow import run_ecommerce_agent
from rag.retrieval import hybrid_search

load_dotenv()


def test_return_policy_response():

    question = "What is your return policy?"

    session_id = str(uuid4())

    # Get actual AI response
    result = run_ecommerce_agent(
        question,
        session_id
    )

    # Retrieve knowledge context
    documents = hybrid_search(
        query=question,
        category="policy",
        top_k=3
    )

    assert documents, "No knowledge documents retrieved"

    context = [
        doc["content"]
        for doc in documents
    ]

    # Create LLM test case
    test_case = LLMTestCase(
        input=question,
        actual_output=result["response"],
        expected_output=(
            "The official return and refund policy "
            "has not yet been published."
        ),
        retrieval_context=context
    )

    # Answer relevancy
    relevancy = AnswerRelevancyMetric(
        threshold=0.7,
        model="gpt-4o-mini",
        include_reason=True
    )

    # Faithfulness
    faithfulness = FaithfulnessMetric(
        threshold=0.8,
        model="gpt-4o-mini",
        include_reason=True
    )

    assert_test(
        test_case,
        [relevancy, faithfulness]
    )