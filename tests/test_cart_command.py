from frontend.cart_command import parse_cart_command


def test_parse_cart_command_add_exact_quantity():
    assert parse_cart_command("Add 2 Rose Soaps") == {
        "action": "add",
        "product_name": "Rose Soaps",
        "quantity": 2,
    }


def test_parse_cart_command_bare_name_defaults_to_one():
    assert parse_cart_command("Neem Soap") == {
        "action": "add",
        "product_name": "Neem Soap",
        "quantity": 1,
    }


def test_parse_cart_command_update_and_remove():
    assert parse_cart_command(
        "Update Rose Soap quantity to 3"
    )["quantity"] == 3
    assert parse_cart_command(
        "Remove Neem Soap"
    )["action"] == "remove"


def test_parse_cart_command_rejects_zero_quantity():
    assert parse_cart_command("Add 0 Rose Soaps") is None
