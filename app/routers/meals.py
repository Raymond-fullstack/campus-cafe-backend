from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
import os
import shutil
import json
from ..database import get_db
from ..models import Meal, User, UserRole
from ..schemas import MealIn, MealOut
from ..deps import require_roles, get_current_user

router = APIRouter(prefix="/api/meals", tags=["meals"])

UPLOAD_DIR = "static/images"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.get("", response_model=list[MealOut])
def list_meals(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(Meal).order_by(Meal.id.desc()).all()


@router.post("", response_model=MealOut)
def create_meal(data_str: str = Form(..., alias="data"), file: UploadFile = File(None), db: Session = Depends(get_db),
                _: User = Depends(require_roles(UserRole.manager, UserRole.super_admin))):
    data = json.loads(data_str)
    if file:
        file_path = f"{UPLOAD_DIR}/{file.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        data['image_url'] = f"/static/images/{file.filename}"
    m = Meal(**data)
    db.add(m); db.commit(); db.refresh(m); return m


@router.put("/{meal_id}", response_model=MealOut)
def update_meal(meal_id: int, data_str: str = Form(..., alias="data"), file: UploadFile = File(None), db: Session = Depends(get_db),
                _: User = Depends(require_roles(UserRole.manager, UserRole.super_admin))):
    data = json.loads(data_str)
    m = db.query(Meal).get(meal_id)
    if not m: raise HTTPException(404, "Meal not found")
    if file:
        file_path = f"{UPLOAD_DIR}/{file.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        data['image_url'] = f"/static/images/{file.filename}"
    for k, v in data.items(): setattr(m, k, v)
    db.commit(); db.refresh(m); return m


@router.delete("/{meal_id}")
def delete_meal(meal_id: int, db: Session = Depends(get_db),
                _: User = Depends(require_roles(UserRole.manager, UserRole.super_admin))):
    m = db.query(Meal).get(meal_id)
    if not m: raise HTTPException(404, "Meal not found")
    if m.image_url:
        file_path = m.image_url.replace("/static/images/", f"{UPLOAD_DIR}/")
        if os.path.exists(file_path):
            os.remove(file_path)
    db.delete(m); db.commit(); return {"ok": True}
