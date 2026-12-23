
from fastapi import FastAPI
from app.api.routes.authentication import router as authentication_router
from app.api.routes.evaluation import router as evaluation_router
from app.api.routes.restaurants import router as restaurants_router
from app.api.routes.users import router as users_router
from app.api.routes.cart import router as cart_router
from app.api.routes.orders import router as orders_router

app = FastAPI(
    title="Twiggy Genie API",
    description="Food ordering API powered by MCP.",
    version="1.0.0",
)


app.include_router(
    evaluation_router,
    prefix="/api",
    tags=["Evaluation"],
)
app.include_router(
    orders_router,
    prefix="/api/orders",
    tags=["Orders"],
)
app.include_router(
    users_router,
    prefix="/api",
    tags=["Users"],
)
app.include_router(
    restaurants_router,
    prefix="/api",
    tags=["Restaurants"],
)
app.include_router(
    authentication_router,
    prefix="/api/auth",
    tags=["Authentication"],
)
app.include_router(
    cart_router,
    prefix="/api/cart",
    tags=["Cart"],
)
@app.get("/health")
def health_check():
    return {"status": "healthy"}
