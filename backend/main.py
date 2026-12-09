from fastapi import FastAPI
from backend.products import router as products_router
from backend.cart import router as cart_router
from backend.orders import router as orders_router
from backend.support import router as support_router
app = FastAPI(
    title="De Lotus Cosmetics API",
    description="Agentic AI E-Commerce Platform",
    version="1.0.0"
)

# Register Product Router
app.include_router(products_router)
app.include_router(cart_router)
app.include_router(orders_router)
app.include_router(support_router)

@app.get("/")
def root():
    return {
        "message": "Welcome to De Lotus Cosmetics"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "De Lotus Cosmetics API",
        "version": "1.0.0"
    }