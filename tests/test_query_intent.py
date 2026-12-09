from agents.query_parser import QueryIntent, extract_query_intent


def test_product_filter_intent():
    intent = extract_query_intent("Find products under ₹500")
    assert intent.intent == QueryIntent.PRODUCT_SEARCH
    assert intent.max_price == 500


def test_category_intent():
    intent = extract_query_intent("Recommend a serum")
    assert intent.intent == QueryIntent.PRODUCT_SEARCH
    assert intent.category == "Serum"


def test_cart_add_intent():
    intent = extract_query_intent("Add 2 Rose Soaps")
    assert intent.intent == QueryIntent.CART_COMMAND
    assert intent.product_name == "Rose Soaps"
    assert intent.quantity == 2


def test_order_intent():
    assert extract_query_intent(
        "Where is my order?"
    ).intent == QueryIntent.ORDER_QUERY


def test_support_intent():
    assert extract_query_intent(
        "What is your return policy?"
    ).intent == QueryIntent.SUPPORT_QUERY


def test_tamil_intent_language():
    intent = extract_query_intent("என் கார்ட் காண்பி")
    assert intent.language == "ta"
