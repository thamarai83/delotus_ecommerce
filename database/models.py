from sqlalchemy import (
    Column, Integer, String, Text,
    Numeric, Boolean, ForeignKey,
    CheckConstraint
)
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.dialects.postgresql import JSONB
Base = declarative_base()


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text)

    products = relationship(
        "Product", back_populates="category"
    )


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    sku = Column(String(50), unique=True, nullable=False)
    description = Column(Text)
    ingredients = Column(Text)
    usage_instructions = Column(Text)
    price = Column(Numeric(10, 2), nullable=False)
    stock_quantity = Column(Integer, default=0, nullable=False)
    image_url = Column(String(500))
    is_active = Column(Boolean, default=True, nullable=False)

    category_id = Column(
        Integer,
        ForeignKey("categories.id"),
        nullable=False
    )

    category = relationship(
        "Category", back_populates="products"
    )

    __table_args__ = (
        CheckConstraint("price >= 0", name="valid_price"),
        CheckConstraint("stock_quantity >= 0", name="valid_stock"),
    )
from sqlalchemy import (
    Column, Integer, String, Text,
    Numeric, Boolean, ForeignKey,
    CheckConstraint, DateTime,
    UniqueConstraint, func
)
from sqlalchemy.orm import declarative_base, relationship

class Cart(Base):
    __tablename__ = "carts"

    id = Column(Integer, primary_key=True)

    session_id = Column(
        String(100),
        unique=True,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    items = relationship(
        "CartItem",
        back_populates="cart",
        cascade="all, delete-orphan"
    )


class WorkflowSession(Base):
    __tablename__ = "workflow_sessions"

    id = Column(Integer, primary_key=True)
    session_id = Column(String(100), unique=True, nullable=False, index=True)
    messages = Column(JSONB, default=list, nullable=False)
    workflow_state = Column(JSONB, default=dict, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class CartMutation(Base):
    __tablename__ = "cart_mutations"

    id = Column(Integer, primary_key=True)
    idempotency_key = Column(String(128), unique=True, nullable=False)
    session_id = Column(String(100), nullable=False, index=True)
    operation = Column(String(30), nullable=False)
    payload_hash = Column(String(64), nullable=False)
    result_json = Column(JSONB, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True)

    cart_id = Column(
        Integer,
        ForeignKey("carts.id", ondelete="CASCADE"),
        nullable=False
    )

    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False
    )

    quantity = Column(
        Integer,
        default=1,
        nullable=False
    )

    cart = relationship(
        "Cart",
        back_populates="items"
    )

    product = relationship("Product")

    __table_args__ = (
        UniqueConstraint(
            "cart_id",
            "product_id",
            name="unique_cart_product"
        ),
        CheckConstraint(
            "quantity > 0",
            name="valid_cart_quantity"
        ),
    )

class OrderApproval(Base):
    __tablename__ = "order_approvals"

    id = Column(Integer, primary_key=True)
    approval_token = Column(String(128), unique=True, nullable=False)
    session_id = Column(String(100), nullable=False, index=True)
    cart_snapshot = Column(JSONB, nullable=False)
    total_amount = Column(Numeric(12, 2), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    approved_at = Column(DateTime(timezone=True))
    used_at = Column(DateTime(timezone=True))
    status = Column(String(20), default="PENDING", nullable=False)


class SupportTicket(Base):
    __tablename__ = "support_tickets"

    id = Column(Integer, primary_key=True)
    ticket_number = Column(String(50), unique=True, nullable=False)
    session_id = Column(String(100), nullable=False, index=True)
    customer_query = Column(Text, nullable=False)
    status = Column(String(20), default="OPEN", nullable=False)
    gmail_status = Column(String(20), default="NOT_SENT", nullable=False)
    gmail_message_id = Column(String(200))
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True)
    order_number = Column(String(50), unique=True, nullable=False)
    session_id = Column(String(100), nullable=False, index=True)
    total_amount = Column(Numeric(12, 2), nullable=False)
    status = Column(String(30), default="PENDING", nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "total_amount >= 0",
            name="valid_order_total"
        ),
    )


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=False
    )

    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False
    )

    product_name = Column(String(200), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    subtotal = Column(Numeric(12, 2), nullable=False)

    __table_args__ = (
        CheckConstraint("quantity > 0", name="valid_order_quantity"),
        CheckConstraint("unit_price >= 0", name="valid_order_price"),
        CheckConstraint(
            "subtotal = quantity * unit_price",
            name="valid_order_subtotal"
        ),
    )
    from sqlalchemy.dialects.postgresql import JSONB


class KnowledgeDocument(Base):
    __tablename__ = "knowledge_documents"

    id = Column(String(50), primary_key=True)
    category = Column(String(100), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    source = Column(String(200), nullable=False)
    embedding = Column(JSONB, nullable=False)
    content_hash = Column(String(64), nullable=False)