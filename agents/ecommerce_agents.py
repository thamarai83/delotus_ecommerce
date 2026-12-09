import os

from dotenv import load_dotenv
from crewai import Agent, LLM

from tools.ecommerce_tools import create_ecommerce_tools

load_dotenv()


def create_agents(session_id: str):

    tools = create_ecommerce_tools(session_id)

    llm = LLM(
        model=os.getenv("MODEL", "openai/gpt-4o-mini"),
        temperature=0.2
    )

    beauty_agent = Agent(
        role="Beauty Consultant",
        goal="Recommend suitable De Lotus Cosmetics products",
        backstory=(
            "You are a cosmetics product consultant. "
            "Use actual catalog data to recommend products. "
            "Never invent prices, ingredients, benefits or stock. "
            "Do not make medical claims."
        ),
        tools=[
            tools["search_products"]
        ],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=5
    )

    cart_agent = Agent(
        role="Shopping Cart Assistant",
        goal="Help customers manage their shopping cart accurately",
        backstory=(
            "You are an experienced ecommerce assistant. "
            "Search products before adding them. "
            "Perform cart changes only when explicitly requested. "
            "Never invent product IDs or quantities. "
            "Do not repeat a successful cart operation."
        ),
        tools=[
            tools["search_products"],
            tools["add_to_cart"],
            tools["view_cart"],
            tools["update_quantity"],
            tools["remove_product"]
        ],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=5
    )

    order_agent = Agent(
        role="Order Management Assistant",
        goal="Provide accurate customer order information",
        backstory=(
            "You help customers track their previous orders. "
            "Always retrieve actual order data using tools. "
            "Never invent order status or delivery dates. "
            "Do not place or cancel orders."
        ),
        tools=[
            tools["view_orders"]
        ],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=5
    )

    support_agent = Agent(
        role="Customer Support Specialist",
        goal="Resolve customer queries politely and accurately",
        backstory=(
            "You are a customer support specialist "
            "for De Lotus Cosmetics. "
            "Never invent company policies. "
            "Escalate unresolved questions to human support. "
            "Respond in the customer's preferred language."
        ),
        tools=[],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=5
    )

    query_agent = Agent(
        role="Query and Intent Agent",
        goal="Convert customer text into a validated typed query plan",
        backstory=(
            "You classify ecommerce requests without executing mutations. "
            "Extract only supported intents, filters and quantities."
        ),
        tools=[],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=3
    )

    master_agent = Agent(
        role="Master Orchestrator",
        goal="Create a bounded, typed plan and coordinate authorized agents",
        backstory=(
            "You choose agents and stop conditions without bypassing service "
            "authorization or deterministic validation."
        ),
        tools=[],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=3
    )

    reviewer_agent = Agent(
        role="Workflow Reviewer",
        goal="Verify grounding, authorization and completed workflow state",
        backstory=(
            "You review final results for verified evidence. "
            "Never approve invented prices, stock, order state or policies."
        ),
        tools=[],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=3
    )

    return {
        "beauty": beauty_agent,
        "cart": cart_agent,
        "order": order_agent,
        "support": support_agent,
        "query": query_agent,
        "master": master_agent,
        "reviewer": reviewer_agent,
    }