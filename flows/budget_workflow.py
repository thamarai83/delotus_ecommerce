from decimal import Decimal

from crewai import Crew, Process, Task
from pydantic import BaseModel, Field

from mcp_server.product_tools import _load_catalog


class KitItem(BaseModel):
    product_id: int
    name: str
    category: str
    price: str
    stock_quantity: int


class SkincareKitPlan(BaseModel):
    budget: str
    total: str
    items: list[KitItem] = Field(max_length=4)
    approved: bool
    add_requested: bool = False


class SkincareKitReview(BaseModel):
    approved: bool
    verified_total: str
    item_count: int
    issues: list[str]


def build_skincare_kit_plan(budget: Decimal) -> SkincareKitPlan:
    products = _load_catalog()
    priority = {"Serum": 0, "Oils": 1, "Lip Balm": 2, "Soaps": 3}
    candidates = [
        product
        for product in products
        if product["is_active"]
        and product["stock_quantity"] > 0
        and product["category"] in priority
    ]
    candidates.sort(key=lambda product: (
        priority[product["category"]],
        Decimal(str(product["price"])),
    ))

    selected = []
    total = Decimal("0.00")
    used_categories = set()
    for product in candidates:
        price = Decimal(str(product["price"]))
        category = product["category"]
        if category in used_categories:
            continue
        if total + price > budget:
            continue
        selected.append(KitItem(
            product_id=product["id"],
            name=product["name"],
            category=category,
            price=f"{price:.2f}",
            stock_quantity=product["stock_quantity"],
        ))
        used_categories.add(category)
        total += price
        if len(selected) == 3:
            break

    return SkincareKitPlan(
        budget=f"{budget:.2f}",
        total=f"{total:.2f}",
        items=selected,
        approved=bool(selected) and total <= budget,
        add_requested=False,
    )


def run_budget_crew(
    beauty_agent,
    reviewer_agent,
    plan: SkincareKitPlan,
) -> SkincareKitReview:
    beauty_task = Task(
        description=(
            "Recommend the following verified skincare kit only; "
            "do not add any cart items and do not invent alternatives.\n"
            f"{plan.model_dump_json(indent=2)}"
        ),
        expected_output=(
            "A budget-safe skincare kit recommendation using only verified catalog items."
        ),
        agent=beauty_agent,
        output_pydantic=SkincareKitPlan,
    )
    reviewer_task = Task(
        description=(
            "Review the beauty recommendation. Verify stock fields, item count, "
            "prices and that the total does not exceed the approved budget."
        ),
        expected_output=(
            "A strict validated review with the verified total and any issues."
        ),
        agent=reviewer_agent,
        context=[beauty_task],
        output_pydantic=SkincareKitReview,
    )
    crew = Crew(
        agents=[beauty_agent, reviewer_agent],
        tasks=[beauty_task, reviewer_task],
        process=Process.sequential,
        memory=False,
        verbose=True,
    )
    result = crew.kickoff()
    if isinstance(result, SkincareKitReview):
        return result
    if hasattr(reviewer_task.output, "pydantic"):
        return reviewer_task.output.pydantic
    raise RuntimeError("Budget workflow reviewer did not return a typed result")
