"""Seed initial super admin + sample meals/food items.

Usage:  python -m app.seed
"""
from decimal import Decimal
from .database import SessionLocal, engine, Base
from .models import (User, UserRole, UserStatus, Account, Meal, FoodItem, FoodCategory)
from .core.security import hash_password


def run():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if not db.query(User).filter(User.email == "admin@cafeteria.com").first():
            admin = User(
                full_name="Super Admin", email="admin@cafeteria.com",
                phone="0000000000", password_hash=hash_password("admin123"),
                role=UserRole.super_admin, status=UserStatus.active,
            )
            db.add(admin); db.flush()
            db.add(Account(user_id=admin.id, current_balance=Decimal(0)))

        if not db.query(User).filter(User.email == "manager@cafeteria.com").first():
            mgr = User(
                full_name="Cafeteria Manager", email="manager@cafeteria.com",
                password_hash=hash_password("manager123"),
                role=UserRole.manager, status=UserStatus.active,
            )
            db.add(mgr); db.flush()
            db.add(Account(user_id=mgr.id, current_balance=Decimal(0)))

        if not db.query(User).filter(User.email == "cashier@cafeteria.com").first():
            csh = User(
                full_name="Front Cashier", email="cashier@cafeteria.com",
                password_hash=hash_password("cashier123"),
                role=UserRole.cashier, status=UserStatus.active, must_change_password=True,
            )
            db.add(csh); db.flush()
            db.add(Account(user_id=csh.id, current_balance=Decimal(0)))

        if db.query(Meal).count() == 0:
            db.add_all([
                Meal(name="Jollof Rice & Chicken", description="Classic plate", price=15.00, is_available=True),
                Meal(name="Fried Rice & Beef", description="House special", price=17.50, is_special=True, discount_percentage=10),
                Meal(name="Beans & Plantain", description="Vegetarian", price=10.00, is_available=True),
            ])
        if db.query(FoodItem).count() == 0:
            db.add_all([
                FoodItem(name="White Rice", price=5, category=FoodCategory.carb),
                FoodItem(name="Jollof Rice", price=6, category=FoodCategory.carb),
                FoodItem(name="Plantain", price=3, category=FoodCategory.carb),
                FoodItem(name="Grilled Chicken", price=8, category=FoodCategory.protein),
                FoodItem(name="Beef Stew", price=7, category=FoodCategory.protein),
                FoodItem(name="Fish", price=9, category=FoodCategory.protein),
                FoodItem(name="Salad", price=4, category=FoodCategory.vegetable),
                FoodItem(name="Steamed Greens", price=3, category=FoodCategory.vegetable),
            ])
        db.commit()
        print("Seed complete. Logins:")
        print("  admin@cafeteria.com / admin123")
        print("  manager@cafeteria.com / manager123")
        print("  cashier@cafeteria.com / cashier123  (must change password)")
    finally:
        db.close()


if __name__ == "__main__":
    run()
