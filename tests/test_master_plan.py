from agents.orchestrator import build_master_plan
from agents.query_parser import extract_query_intent


def test_product_search_plan_is_bounded():
    typed = extract_query_intent("Find products under ₹500")
    plan = build_master_plan(typed)
    assert plan.intent == "product_search"
    assert len(plan.steps) <= 6
    assert plan.max_tool_actions == 6


def test_cart_plan_validates_before_execution():
    typed = extract_query_intent("Add 2 Rose Soaps")
    plan = build_master_plan(typed)
    actions = [step.action for step in plan.steps]
    assert "route" in actions
    assert "validate_cart" in actions
    assert actions.index("validate_cart") < actions.index("execute")


def test_support_plan_includes_retrieval_and_review():
    typed = extract_query_intent("What is your return policy?")
    plan = build_master_plan(typed)
    actions = [step.action for step in plan.steps]
    assert "retrieve" in actions
    assert "review" in actions
