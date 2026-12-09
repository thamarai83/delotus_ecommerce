from decimal import Decimal

from flows.budget_workflow import build_skincare_kit_plan


def test_skincare_kit_stays_within_budget():
    plan = build_skincare_kit_plan(Decimal("1000"))
    assert plan.approved
    assert Decimal(plan.total) <= Decimal(plan.budget)
    assert len(plan.items) <= 3


def test_skincare_kit_does_not_add_cart_items():
    plan = build_skincare_kit_plan(Decimal("1000"))
    assert plan.add_requested is False


def test_skincare_kit_items_are_in_stock():
    plan = build_skincare_kit_plan(Decimal("1000"))
    assert all(item.stock_quantity > 0 for item in plan.items)
