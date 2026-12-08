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
    place_order,
    get_order_history
)
from decimal import Decimal
from uuid import uuid4
import httpx
load_dotenv()
@ui.page("/")
def home():

    ui.colors(
        primary="#795548",
        secondary="#C9A88D",
        accent="#D4AF37"
    )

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
                result = place_order(session_id)

                refresh_cart()
                render_cart.refresh()

                ui.notify(
                    f'Order created: {result["order_number"]}',
                    type="positive"
                )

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
        "items-center justify-between"
    ):
        ui.label("DE LOTUS COSMETICS").classes(
            "text-2xl font-bold"
        )

        with ui.row().classes("items-center gap-4"):
            ui.button(
    "AI Assistant",
    icon="smart_toy",
    on_click=show_chatbot
).props("flat").classes("text-white")
            ui.button(
                "My Orders",
                icon="receipt_long",
                on_click=show_orders
            ).props("flat").classes("text-white")
            ui.button(
    icon="shopping_cart",
    color=None,
    on_click=show_cart
).props("flat round size=lg").classes("text-white")
            cart_count = ui.label("Cart (0)").classes(
                "text-lg font-bold"
            )

            cart_total = ui.label("₹0.00").classes(
                "text-xl font-bold"
            )
            # Restore existing cart
    try:
        refresh_cart()
    except httpx.HTTPError:
        ui.notify("Unable to restore cart", type="negative")

    # Product listing
    with ui.column().classes(
        "w-full items-center p-8"
    ):
        ui.label(
            "Welcome to De Lotus Cosmetics"
        ).classes("text-4xl font-bold")

        ui.label(
            "Discover your natural beauty"
        ).classes("text-xl text-gray-500")

        ui.separator()

        ui.label("Our Products").classes(
            "text-3xl font-bold"
        )

        try:
            products = get_products()

            with ui.row().classes(
                "w-full justify-center gap-6"
            ):
                for product in products:

                    with ui.card().classes("w-64 p-4"):

                        if product["image_url"]:
                            ui.image(product["image_url"])
                        else:
                            ui.icon(
                                "spa",
                                size="xl",
                                color="primary"
                            ).classes("self-center")

                        ui.label(product["category"]).classes(
                            "text-gray-500"
                        )

                        ui.label(product["name"]).classes(
                            "text-xl font-bold"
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
                        ).classes("w-full")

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