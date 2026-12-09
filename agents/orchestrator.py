from uuid import uuid4

from pydantic import BaseModel, Field

from agents.query_parser import TypedQuery


class PlanStep(BaseModel):
    action: str
    agent: str | None = None
    description: str
    required: bool = True


class MasterPlan(BaseModel):
    request_id: str
    intent: str
    steps: list[PlanStep] = Field(max_length=6)
    stop_conditions: list[str]
    max_replans: int = Field(default=0, ge=0, le=2)
    max_tool_actions: int = Field(default=6, ge=1, le=6)


def build_master_plan(typed_query: TypedQuery) -> MasterPlan:
    intent = typed_query.intent.value
    agent_name = {
        "support_query": "support",
        "order_query": "order",
        "cart_command": "cart",
        "product_search": "beauty",
        "unknown": "support",
    }[intent]

    steps = [
        PlanStep(
            action="route",
            agent=agent_name,
            description=f"Route the typed {intent} request to the {agent_name} agent.",
        )
    ]

    if intent in {"support_query", "product_search"}:
        steps.append(PlanStep(
            action="retrieve",
            agent="knowledge",
            description="Retrieve relevant verified knowledge with metadata filtering.",
        ))

    if intent == "cart_command":
        steps.append(PlanStep(
            action="validate_cart",
            agent="cart",
            description="Validate exact product, quantity and stock before a mutation.",
        ))

    steps.append(PlanStep(
        action="execute",
        agent=agent_name,
        description=f"Execute the approved {agent_name} workflow.",
    ))
    steps.append(PlanStep(
        action="review",
        agent="reviewer",
        description="Review completion, grounding and authorization before responding.",
    ))
    steps.append(PlanStep(
        action="respond",
        description="Return a truthful response and refresh only verified UI state.",
    ))

    return MasterPlan(
        request_id=str(uuid4()),
        intent=intent,
        steps=steps[:6],
        stop_conditions=[
            "No authorized mutation is possible.",
            "Review cannot verify the result.",
            "The workflow reaches the configured action limit.",
        ],
        max_replans=0,
        max_tool_actions=6,
    )
