import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import asyncio
from nicegui import ui, app
from nicegui import run
from flows.ecommerce_flow import run_ecommerce_agent
import os
from dotenv import load_dotenv
from frontend.api_client import (
    get_products,
    add_product_to_cart,
    get_cart,
    update_cart_quantity,
    remove_product_from_cart,
    prepare_checkout,
    approve_checkout,
    place_order,
    get_order_history,
    create_support_ticket,
    draft_support_email,
    send_support_email,
)
from decimal import Decimal
from uuid import uuid4
import httpx
from frontend.cart_command import parse_cart_command
from mcp_server.client import call_tool_sync
from frontend.brand_art import brand_logo_source
from frontend.product_art import product_image_source
load_dotenv()
app.add_static_files(
    "/static",
    PROJECT_ROOT / "frontend" / "static",
)

@ui.page("/")
def home():

    ui.colors(
        primary="#6E205D",
        secondary="#D9A6CA",
        accent="#B7448A"
    )
    ui.add_head_html("""
        <style>
            :root {
                --lotus-plum: #401137;
                --lotus-primary: #6E205D;
                --lotus-magenta: #963477;
                --lotus-pink: #C65A9C;
                --lotus-lavender: #F1E5F3;
                --lotus-blush: #FFF8FC;
                --lotus-border: #EAD8E8;
            }

            body, .q-page {
                background: linear-gradient(180deg, #FFFBFE 0%, #FBF4FA 100%);
                color: var(--lotus-plum);
            }

            .lotus-header {
                background: linear-gradient(100deg, #FFF9F1 0%, #FFF5F8 58%, #F8EDF8 100%) !important;
                box-shadow: 0 3px 14px rgba(64, 17, 55, .09);
                border-bottom: 1px solid #EAD8E8;
                min-height: 98px;
                padding: 8px 24px;
                gap: 18px;
            }

            .lotus-header .q-btn {
                border-radius: 999px;
                color: var(--lotus-plum) !important;
                transition: background .2s ease, transform .2s ease;
            }

            .lotus-header .q-btn:hover {
                background: rgba(110, 32, 93, .08);
                transform: translateY(-1px);
            }

            .lotus-brand-logo {
                width: 260px;
                height: 88px;
                flex: 0 0 auto;
            }

            .lotus-header-nav {
                flex-wrap: wrap;
                justify-content: flex-end;
                gap: 8px 16px;
            }

            .lotus-header .lotus-header-action {
                color: var(--lotus-plum) !important;
                font-weight: 600;
            }

            .lotus-header-cart {
                color: var(--lotus-plum) !important;
                white-space: nowrap;
            }

            .lotus-page {
                max-width: 1440px;
                margin: 0 auto;
                color: var(--lotus-plum);
            }

            .lotus-hero-title {
                color: var(--lotus-plum);
                letter-spacing: -.03em;
            }

            .lotus-hero-kicker {
                padding: 6px 14px;
                border: 1px solid #EAD8E8;
                border-radius: 999px;
                background: #F7ECF5;
                color: var(--lotus-primary);
                font-size: .75rem;
                font-weight: 700;
                letter-spacing: .13em;
            }

            .lotus-hero-subtitle {
                color: #806477;
            }

            .lotus-section-title {
                color: var(--lotus-primary);
            }

            .lotus-products-grid {
                display: grid !important;
                grid-template-columns: repeat(auto-fit, minmax(min(100%, 240px), 1fr));
                gap: 24px;
                width: min(1200px, 100%);
                align-items: stretch;
            }

            .lotus-product-card {
                width: 100% !important;
                min-height: 300px;
                border: 1px solid var(--lotus-border);
                border-radius: 20px;
                background: linear-gradient(160deg, #FFFFFF 0%, #FFF9FD 100%);
                box-shadow: 0 8px 24px rgba(79, 28, 69, .09);
                transition: transform .2s ease, box-shadow .2s ease;
            }

            .lotus-product-card:hover {
                transform: translateY(-4px);
                box-shadow: 0 14px 30px rgba(79, 28, 69, .15);
            }

            .lotus-product-card .q-img {
                border-radius: 14px;
            }

            .lotus-product-image {
                height: 170px;
                margin-bottom: 14px;
                overflow: hidden;
                border-radius: 15px;
                background: var(--lotus-lavender);
            }

            .lotus-product-name {
                color: #35102F;
            }

            .lotus-add-button, .lotus-primary-button {
                background: linear-gradient(100deg, #6E205D, #963477) !important;
                border-radius: 12px;
                box-shadow: 0 5px 12px rgba(110, 32, 93, .2);
            }

            .q-card {
                border: 1px solid var(--lotus-border);
                border-radius: 18px;
            }

            .q-dialog .q-card {
                background: linear-gradient(160deg, #FFFFFF, #FFF8FC);
            }

            .q-field--outlined .q-field__control:before {
                border-color: #D7B5D0;
            }

            .q-field--focused .q-field__control:after {
                border-color: var(--lotus-primary);
            }

            @media (max-width: 700px) {
                .lotus-header {
                    padding: 0 12px;
                    min-height: 74px;
                    gap: 6px;
                }

                .lotus-brand-logo {
                    width: 170px;
                    height: 58px;
                }

                .lotus-header-nav {
                    gap: 2px;
                }

                .lotus-header .lotus-header-action {
                    min-width: 36px;
                    padding: 0 6px;
                }

                .lotus-products-grid {
                    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
                    gap: 14px;
                }

                .lotus-product-card {
                    min-height: 280px;
                    padding: 12px;
                }
            }
        </style>
    """)

    if "cart_session_id" not in app.storage.user:
        app.storage.user["cart_session_id"] = str(uuid4())

    session_id = app.storage.user["cart_session_id"]
    
    def refresh_cart():
        cart = get_cart(session_id)

        cart_count.set_text(
            f'Cart ({cart["total_quantity"]})'
        )

        cart_total.set_text(
            f'₹{Decimal(cart["grand_total"]):.2f}'
        )

    def handle_add_to_cart(product):
        try:
            add_product_to_cart(
                session_id,
                product["id"],
                1
            )

            refresh_cart()

            ui.notify(
                f'{product["name"]} added to cart',
                type="positive"
            )

        except httpx.HTTPError:
            ui.notify(
                "Unable to update cart. Please try again.",
                type="negative"
            )
    def show_cart():

        def change_quantity(product_id, quantity):

            try:
                update_cart_quantity(
                    session_id,
                    product_id,
                    quantity
                )

                refresh_cart()
                render_cart.refresh()
                

            except httpx.HTTPError:
                ui.notify(
                    "Unable to update quantity. Check stock.",
                    type="negative"
                )
        def remove_item(product_id):
            try:
                remove_product_from_cart(session_id, product_id)
                refresh_cart()
                render_cart.refresh()

                ui.notify(
                    "Product removed successfully",
                    type="positive"
                )

            except httpx.HTTPError as error:
                print("Delete Error:", error)
                ui.notify(
                    "Unable to remove product",
                    type="negative"
                )
        def handle_checkout():
            try:
                approval = prepare_checkout(session_id)

                with ui.dialog() as approval_dialog:
                    with ui.card().classes("w-full max-w-md p-6"):
                        ui.label("Approve Checkout").classes(
                            "text-xl font-bold"
                        )
                        ui.label(
                            f'Total: ₹{approval["total_amount"]}'
                        )
                        ui.label(
                            "This approval expires at "
                            f'{approval["expires_at"]}'
                        ).classes("text-sm text-gray-600")

                        def confirm_checkout():
                            try:
                                approve_checkout(
                                    session_id,
                                    approval["approval_token"],
                                )
                                result = place_order(
                                    session_id,
                                    approval["approval_token"],
                                )
                                approval_dialog.close()
                                refresh_cart()
                                render_cart.refresh()
                                ui.notify(
                                    f'Order created: {result["order_number"]}',
                                    type="positive",
                                )
                            except httpx.HTTPError:
                                ui.notify(
                                    "Checkout approval failed or expired.",
                                    type="negative",
                                )

                        ui.button(
                            "Approve and Place Order",
                            on_click=confirm_checkout,
                        ).classes("w-full")
                        ui.button(
                            "Cancel",
                            on_click=approval_dialog.close,
                        ).props("flat").classes("w-full")

                approval_dialog.open()
            except httpx.HTTPError:
                ui.notify(
                    "Checkout failed. Please check your cart.",
                    type="negative"
                )
        @ui.refreshable
        def render_cart():

            cart = get_cart(session_id)

            if not cart["items"]:
                ui.label("Your cart is empty")

            for item in cart["items"]:

                with ui.row().classes(
                    "w-full items-center justify-between"
                ):

                    with ui.column().classes("gap-1"):

                        ui.label(
                            item["product_name"]
                        ).classes("font-bold")

                        ui.label(f'₹{item["price"]}')

                    with ui.row().classes("items-center"):

                        minus_button = ui.button(
                            icon="remove",
                            on_click=lambda i=item:
                                change_quantity(
                                    i["product_id"],
                                    i["quantity"] - 1
                                )
                        ).props("flat round")

                        if item["quantity"] <= 1:
                            minus_button.disable()

                        ui.label(str(item["quantity"]))

                        ui.button(
                            icon="add",
                            on_click=lambda i=item:
                                change_quantity(
                                    i["product_id"],
                                    i["quantity"] + 1
                                )
                        ).props("flat round")
                    ui.button(
                        icon="delete",
                        color="red",
                        on_click=lambda i=item: remove_item(i["product_id"])
                        ).props("flat round") 
                       

                    ui.label(
                        f'₹{item["subtotal"]}'
                    ).classes("font-bold")

                ui.separator()

            ui.label(
                f'Total Items: {cart["total_quantity"]}'
            )

            ui.label(
                f'Grand Total: ₹{cart["grand_total"]}'
            ).classes("text-2xl font-bold text-primary")
            checkout_button = ui.button(
                "Place Order",
                icon="shopping_bag",
                on_click=handle_checkout
            ).classes("w-full")

            if not cart["items"]:
                checkout_button.disable()

        try:

            with ui.dialog() as dialog:

                with ui.card().classes("w-full max-w-2xl p-6"):

                    ui.label("My Shopping Cart").classes(
                        "text-2xl font-bold"
                    )

                    ui.separator()

                    render_cart()

                    ui.button(
                        "Continue Shopping",
                        on_click=dialog.close
                    ).classes("w-full")

            dialog.open()

        except httpx.HTTPError:
            ui.notify(
                "Unable to load cart",
                type="negative"
            )  
    def show_orders():
        try:
            orders = get_order_history(session_id)

            with ui.dialog() as dialog:
                with ui.card().classes("w-full max-w-2xl p-6"):

                    ui.label("My Orders").classes(
                        "text-2xl font-bold"
                    )

                    ui.separator()

                    if not orders:
                        ui.label("No orders found")

                    for order in orders:
                        with ui.card().classes("w-full"):
                            ui.label(
                                order["order_number"]
                            ).classes("font-bold")

                            ui.label(
                                f'Amount: ₹{order["total_amount"]}'
                            )

                            ui.label(
                                f'Status: {order["status"]}'
                            ).classes("text-orange-600")

                            ui.label(
                                order["created_at"][:10]
                            )

                    ui.button(
                        "Close",
                        on_click=dialog.close
                    ).classes("w-full")

            dialog.open()

        except httpx.HTTPError:
            ui.notify(
                "Unable to load orders",
                type="negative"
            )

    def show_support():
        with ui.dialog() as dialog:
            with ui.card().classes("w-full max-w-xl p-6"):
                ui.label("Contact Support").classes("text-2xl font-bold")
                ui.label(
                    "Describe your question. We will save it as a support ticket "
                    "and show you the email draft before asking for approval."
                ).classes("text-sm text-gray-600")
                question_input = ui.textarea(
                    "Your query",
                    placeholder="Tell us how we can help...",
                ).classes("w-full").props("autogrow")
                result_area = ui.column().classes("w-full")
                submit_button = ui.button(
                    "Create Support Ticket",
                    icon="support_agent",
                ).classes("w-full lotus-primary-button")

                async def submit_query():
                    customer_query = (question_input.value or "").strip()
                    if not customer_query:
                        ui.notify(
                            "Please enter your question.",
                            type="warning",
                        )
                        return

                    submit_button.disable()
                    try:
                        ticket = await run.io_bound(
                            create_support_ticket,
                            session_id,
                            customer_query,
                        )
                    except httpx.HTTPError:
                        submit_button.enable()
                        ui.notify(
                            "Unable to create a support ticket. Please try again.",
                            type="negative",
                        )
                        return

                    question_input.disable()
                    with result_area:
                        ui.separator()
                        ui.label(
                            f'Ticket created: {ticket["ticket_number"]}'
                        ).classes("font-bold text-primary")
                        ui.label("Status: Open")

                    try:
                        draft = await run.io_bound(
                            draft_support_email,
                            session_id,
                            ticket["ticket_number"],
                            customer_query,
                        )
                    except httpx.HTTPError:
                        with result_area:
                            ui.label(
                                "The ticket is saved, but its email draft "
                                "could not be prepared."
                            ).classes("text-orange-700")
                        return

                    recipient = draft.get("recipient")
                    with result_area:
                        ui.label("Email draft").classes("font-bold")
                        ui.label(
                            f'To: {recipient}' if recipient
                            else "To: No support email is configured"
                        ).classes("text-sm")
                        ui.label(
                            f'Subject: {draft["subject"]}'
                        ).classes("text-sm")
                        ui.textarea(
                            "Message",
                            value=draft["body"],
                        ).props("readonly autogrow").classes("w-full")

                        if not recipient:
                            ui.label(
                                "Your ticket is saved. Email cannot be sent "
                                "until a support recipient is configured."
                            ).classes("text-orange-700")
                            return

                        async def approve_email():
                            email_button.disable()
                            try:
                                result = await run.io_bound(
                                    send_support_email,
                                    session_id,
                                    ticket["ticket_number"],
                                    customer_query,
                                    recipient,
                                    True,
                                )
                            except httpx.HTTPError:
                                with result_area:
                                    ui.label(
                                        "Email submission status could not be "
                                        "confirmed. Please do not retry; contact "
                                        "support with the ticket reference."
                                    ).classes("text-orange-700")
                                return

                            with result_area:
                                if result.get("gmail_status") == "SUBMITTED":
                                    ui.label(
                                        "Email submitted to the configured "
                                        "transport. Delivery is not confirmed."
                                    ).classes("text-green-700")
                                else:
                                    ui.label(
                                        "Email was not sent: "
                                        f'{result.get("reason", "transport unavailable")}'
                                    ).classes("text-orange-700")

                        email_button = ui.button(
                            "Approve & Send Email",
                            icon="mail",
                            on_click=approve_email,
                        ).classes("w-full lotus-primary-button")

                submit_button.on_click(submit_query)
                ui.button("Close", on_click=dialog.close).props("flat").classes(
                    "w-full"
                )

        dialog.open()

    def show_chatbot():
        busy = False

        async def send_message():
            nonlocal busy
            question = (message_input.value or "").strip()
            if not question or busy:
                return

            busy = True
            message_input.value = ""
            send_button.disable()
            with chat_area:
                ui.chat_message(text=question, name="You", sent=True)
            status.set_text("AI Agent is processing...")
            scroll_area.scroll_to(percent=1.0)

            if cart_command_switch.value:
                command = parse_cart_command(question)
                if command is None:
                    ui.notify(
                        "Enter a valid cart command.",
                        type="negative",
                    )
                    busy = False
                    status.set_text("")
                    send_button.enable()
                    return

                try:
                    if command["action"] == "get_cart":
                        tool_name = "get_cart"
                        arguments = {}
                    elif command["action"] == "add":
                        tool_name = "add_to_cart"
                        arguments = {
                            "product_name": command["product_name"],
                            "quantity": command["quantity"],
                        }
                    elif command["action"] == "update":
                        tool_name = "update_cart_quantity"
                        arguments = {
                            "product_name": command["product_name"],
                            "quantity": command["quantity"],
                        }
                    else:
                        tool_name = "remove_from_cart"
                        arguments = {
                            "product_name": command["product_name"],
                        }

                    with chat_area:
                        with ui.expansion(
                            "Live MCP Workflow",
                            icon="account_tree",
                            value=True,
                        ).classes("w-full"):
                            mcp_workflow_area = ui.column().classes(
                                "w-full gap-2"
                            )

                    def render_mcp_event(message, failed=False):
                        with mcp_workflow_area:
                            with ui.row().classes("items-center"):
                                ui.icon(
                                    "error" if failed else "sync",
                                    color="red" if failed else "orange",
                                )
                                ui.label(message).classes("text-sm")
                        scroll_area.scroll_to(percent=1.0)

                    render_mcp_event(f"MCP tool started: {tool_name}")
                    result = await run.io_bound(
                        call_tool_sync,
                        tool_name,
                        arguments,
                        session_id,
                    )
                    render_mcp_event(f"MCP tool completed: {tool_name}")
                    refresh_cart()
                    with chat_area:
                        ui.markdown(
                            f"**Cart MCP:** {result.get('message', 'Cart updated successfully')}"
                        )
                except Exception as error:
                    print("Cart MCP Error:", type(error).__name__)
                    if "mcp_workflow_area" in locals():
                        render_mcp_event(
                            f"MCP tool failed: {tool_name}",
                            failed=True,
                        )
                    with chat_area:
                        ui.label(
                            "No cart change was made. Check the exact product name, quantity and stock."
                        ).classes("text-red-600")
                finally:
                    busy = False
                    status.set_text("")
                    send_button.enable()
                    scroll_area.scroll_to(percent=1.0)
                return

            try:
                event_queue = asyncio.Queue()
                loop = asyncio.get_running_loop()

                def on_event(event):
                    loop.call_soon_threadsafe(
                        event_queue.put_nowait, dict(event)
                    )

                with chat_area:
                    with ui.expansion(
                        "Live Agent Workflow",
                        icon="account_tree",
                        value=True
                    ).classes("w-full"):
                        workflow_area = ui.column().classes("w-full gap-2")

                def render_event(event):
                    completed = event.get("status") == "completed"
                    failed = event.get("status") == "failed"
                    with workflow_area:
                        with ui.row().classes("items-center"):
                            ui.icon(
                                "error" if failed else (
                                    "check_circle" if completed else "sync"
                                ),
                                color="red" if failed else (
                                    "green" if completed else "orange"
                                )
                            )
                            ui.label(event["message"]).classes("text-sm")
                    scroll_area.scroll_to(percent=1.0)

                async def execute_agent():
                    return await run.io_bound(
                        run_ecommerce_agent, question, session_id, on_event
                    )

                agent_task = asyncio.create_task(execute_agent())

                while not agent_task.done():
                    try:
                        event = await asyncio.wait_for(
                            event_queue.get(), timeout=0.2
                        )
                        render_event(event)
                    except asyncio.TimeoutError:
                        continue

                # Render any events queued just before completion.
                while not event_queue.empty():
                    render_event(event_queue.get_nowait())

                result = await agent_task
                with chat_area:
                    ui.label(
                        f'Agent: {result["agent"].title()}'
                    ).classes("text-sm text-primary font-bold")
                    ui.markdown(result["response"]).classes("w-full")

                    if result.get("plan"):
                        with ui.expansion(
                            "Master Plan",
                            icon="route",
                        ).classes("w-full"):
                            for step in result["plan"].get("steps", []):
                                ui.label(
                                    f'{step["action"]}: {step["description"]}'
                                ).classes("text-sm")

                    if result.get("review"):
                        review = result["review"]
                        with ui.expansion(
                            "Deterministic Review",
                            icon="fact_check",
                        ).classes("w-full"):
                            ui.label(
                                "Approved" if review["approved"] else "Not approved"
                            ).classes(
                                "text-green-700"
                                if review["approved"] else "text-red-700"
                            )
                            for issue in review.get("issues", []):
                                ui.label(issue).classes("text-sm text-red-700")

                    if result.get("sources"):
                        with ui.expansion(
                            "Retrieved Knowledge Sources", icon="menu_book"
                        ).classes("w-full"):
                            for source in result["sources"]:
                                with ui.card().classes("w-full p-2"):
                                    ui.label(
                                        f'{source.get("id", "")} - {source.get("title", "")} '
                                    ).classes("font-bold text-primary")
                                    ui.label(
                                        f'Source: {source.get("source", "Unknown")}'
                                    ).classes("text-sm")
                                    score = source.get("semantic_score")
                                    if isinstance(score, (int, float)):
                                        ui.label(
                                            f"Semantic similarity: {score:.4f}"
                                        ).classes("text-xs text-gray-500")
            except Exception as error:
                print("AI Assistant Error:", type(error).__name__)
                with chat_area:
                    ui.label(
                        "Unable to process your request. Please try again."
                    ).classes("text-red-600")
            finally:
                busy = False
                status.set_text("")
                send_button.enable()
                scroll_area.scroll_to(percent=1.0)

        with ui.dialog() as dialog:
            with ui.card().classes("w-full max-w-2xl p-4"):
                ui.label("De Lotus AI Assistant").classes("text-2xl font-bold")
                ui.separator()
                with ui.scroll_area().classes("w-full h-80") as scroll_area:
                    with ui.column().classes("w-full") as chat_area:
                        ui.chat_message(
                            text="Hello! How can I help you today?",
                            name="De Lotus AI"
                        )
                status = ui.label("").classes("text-primary")
                cart_command_switch = ui.switch(
                    "Cart command mode",
                    value=False,
                )
                with ui.row().classes("w-full items-center"):
                    message_input = ui.input(
                        placeholder="Ask about products, cart or orders..."
                    ).classes("flex-grow")
                    message_input.on("keydown.enter", send_message)
                    send_button = ui.button(icon="send", on_click=send_message)
                ui.button("Close", on_click=dialog.close)
        dialog.open()

    # Header
    with ui.header().classes(
        "lotus-header items-center justify-between"
    ):
        ui.image(brand_logo_source()).props(
            'fit="contain" alt="De Lotus Cosmetics"'
        ).classes("lotus-brand-logo")

        with ui.row().classes("lotus-header-nav items-center"):
            ui.button(
    "AI Assistant",
    icon="smart_toy",
    on_click=show_chatbot
).props("flat").classes("lotus-header-action")
            ui.button(
                "Support",
                icon="support_agent",
                on_click=show_support,
            ).props("flat").classes("lotus-header-action")
            ui.button(
                "My Orders",
                icon="receipt_long",
                on_click=show_orders
            ).props("flat").classes("lotus-header-action")
            ui.button(
    icon="shopping_cart",
    color=None,
    on_click=show_cart
).props("flat round size=lg").classes("lotus-header-action")
            cart_count = ui.label("Cart (0)").classes(
                "lotus-header-cart text-lg font-bold"
            )

            cart_total = ui.label("₹0.00").classes(
                "lotus-header-cart text-xl font-bold"
            )
            # Restore existing cart
    try:
        refresh_cart()
    except httpx.HTTPError:
        ui.notify("Unable to restore cart", type="negative")

    # Product listing
    with ui.column().classes(
        "lotus-page w-full items-center p-8"
    ):
        ui.label("BOTANICAL BEAUTY • THOUGHTFUL SELF-CARE").classes(
            "lotus-hero-kicker"
        )
        ui.label(
            "Welcome to De Lotus Cosmetics"
        ).classes("lotus-hero-title text-4xl font-bold")

        ui.label(
            "Nature-inspired rituals, made to feel like you."
        ).classes("lotus-hero-subtitle text-xl")

        ui.separator()

        ui.label("Our Products").classes(
            "lotus-section-title text-3xl font-bold"
        )

        try:
            products = get_products()

            with ui.row().classes("lotus-products-grid"):
                for product in products:

                    with ui.card().classes("lotus-product-card p-4"):

                        ui.image(
                            product_image_source(product)
                        ).props(
                            'fit="contain"'
                        ).classes("lotus-product-image w-full")

                        ui.label(product["category"]).classes(
                            "text-gray-500"
                        )

                        ui.label(product["name"]).classes(
                            "lotus-product-name text-xl font-bold"
                        )

                        price = Decimal(str(product["price"]))

                        ui.label(f"₹{price:.2f}").classes(
                            "text-2xl font-bold text-primary"
                        )

                        stock = product["stock_quantity"]

                        ui.label(
                            f"In Stock: {stock}"
                            if stock > 0 else "Out of Stock"
                        ).classes(
                            "text-green-700"
                            if stock > 0 else "text-red-700"
                        )

                        button = ui.button(
                            "Add to Cart",
                            icon="shopping_cart",
                            on_click=lambda p=product:
                                handle_add_to_cart(p)
                        ).classes("w-full lotus-add-button")

                        if stock <= 0:
                            button.disable()

        except httpx.HTTPError:
            ui.label("Unable to load products")


ui.run(
    host="127.0.0.1",
    port=8080,
    title="De Lotus Cosmetics",
    reload=False,
    storage_secret=os.environ["STORAGE_SECRET"]
)