from agents.orchestrator import build_master_plan
from agents.query_parser import extract_query_intent
from flows.reviewer import apply_bounded_replan, review_workflow_result


def test_review_accepts_verified_response():
    plan = build_master_plan(
        extract_query_intent("What is your return policy?")
    )
    review = review_workflow_result(
        plan,
        "The official policy has not been published.",
        [{"id": "KB005"}],
    )
    assert review.approved


def test_review_rejects_missing_response():
    plan = build_master_plan(
        extract_query_intent("Find products under ₹500")
    )
    review = review_workflow_result(plan, "", [])
    assert not review.approved
    assert review.replans_used == 0


def test_bounded_replan_stops_after_limit():
    plan = build_master_plan(
        extract_query_intent("Find products under ₹500")
    )
    plan.max_replans = 1
    review = review_workflow_result(plan, "", [])
    should_replan, _ = apply_bounded_replan(plan, review)
    assert should_replan
    stopped, stopped_review = apply_bounded_replan(
        plan,
        review.model_copy(update={"replans_used": 1}),
    )
    assert not stopped
    assert stopped_review.stop_reason
