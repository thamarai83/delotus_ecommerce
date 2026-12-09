from backend.workflow_sanitizer import sanitize_workflow_data


def test_workflow_state_redacts_sensitive_fields():
    safe = sanitize_workflow_data({
        "plan": "verified",
        "api_token": "should-not-persist",
        "payment_card": "4111111111111111",
        "nested": {"password": "secret"},
    })
    assert safe == {
        "plan": "verified",
        "nested": {},
    }


def test_workflow_state_limits_list_length():
    safe = sanitize_workflow_data(list(range(60)))
    assert len(safe) == 50
