from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .core.config import settings
from .routers import auth, users, accounts, meals, food_items, orders, transactions

app = FastAPI(title="Cafeteria Account Management System", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(accounts.router)
app.include_router(meals.router)
app.include_router(food_items.router)
app.include_router(orders.router)
app.include_router(transactions.router)


@app.get("/")
def root():
    return {"app": "Cafeteria Account Management System", "docs": "/docs"}
