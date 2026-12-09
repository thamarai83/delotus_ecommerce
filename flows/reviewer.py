from pydantic import BaseModel, Field

from agents.orchestrator import MasterPlan


class ReviewResult(BaseModel):
    approved: bool
    issues: list[str]
    replans_used: int = Field(default=0, ge=0, le=2)
    replan_allowed: bool
    stop_reason: str | None = None


def review_workflow_result(
    plan: MasterPlan,
    response: str,
    sources: list[dict] | None = None,
    replans_used: int = 0,
) -> ReviewResult:
    issues = []
    if not response or not response.strip():
        issues.append("The workflow produced no response.")

    if plan.intent in {"support_query", "product_search"}:
        if not sources:
            issues.append("The retrieval-dependent response has no verified sources.")

    if replans_used > plan.max_replans:
        issues.append("The replan limit was exceeded.")

    replan_allowed = (
        not issues
        or (
            replans_used < plan.max_replans
            and replans_used < 2
        )
    )
    if not replan_allowed and issues:
        stop_reason = "Review stopped: no safe correction or replan remains."
    else:
        stop_reason = None

    return ReviewResult(
        approved=not issues,
        issues=issues,
        replans_used=replans_used,
        replan_allowed=replan_allowed,
        stop_reason=stop_reason,
    )


def apply_bounded_replan(
    plan: MasterPlan,
    review: ReviewResult,
) -> tuple[bool, ReviewResult]:
    if review.approved:
        return False, review
    if review.replans_used >= plan.max_replans or review.replans_used >= 2:
        stopped = review.model_copy(
            update={
                "approved": False,
                "replan_allowed": False,
                "stop_reason": "Review stopped at the bounded replan limit.",
            }
        )
        return False, stopped

    next_review = review.model_copy(
        update={
            "replans_used": review.replans_used + 1,
            "replan_allowed": True,
            "stop_reason": None,
        }
    )
    return True, next_review
