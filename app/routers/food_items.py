from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
import os
import shutil
import json
from ..database import get_db
from ..models import FoodItem, User, UserRole
from ..schemas import FoodItemIn, FoodItemOut
from ..deps import require_roles, get_current_user

router = APIRouter(prefix="/api/food-items", tags=["food-items"])

UPLOAD_DIR = "static/images"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.get("", response_model=list[FoodItemOut])
def list_items(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(FoodItem).order_by(FoodItem.category, FoodItem.name).all()


@router.post("", response_model=FoodItemOut)
def create_item(data_str: str = Form(..., alias="data"), file: UploadFile = File(None), db: Session = Depends(get_db),
                _: User = Depends(require_roles(UserRole.manager, UserRole.super_admin))):
    data = json.loads(data_str)
    if file:
        file_path = f"{UPLOAD_DIR}/{file.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        data['image_url'] = f"/static/images/{file.filename}"
    else:
        data['image_url'] = None
    f = FoodItem(**data)
    db.add(f); db.commit(); db.refresh(f); return f


@router.put("/{item_id}", response_model=FoodItemOut)
def update_item(item_id: int, data_str: str = Form(..., alias="data"), file: UploadFile = File(None), db: Session = Depends(get_db),
                _: User = Depends(require_roles(UserRole.manager, UserRole.super_admin))):
    data = json.loads(data_str)
    f = db.query(FoodItem).get(item_id)
    if not f: raise HTTPException(404, "Food item not found")
    if file:
        file_path = f"{UPLOAD_DIR}/{file.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        data['image_url'] = f"/static/images/{file.filename}"
    for k, v in data.items(): setattr(f, k, v)
    db.commit(); db.refresh(f); return f


@router.delete("/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db),
                _: User = Depends(require_roles(UserRole.manager, UserRole.super_admin))):
    f = db.query(FoodItem).get(item_id)
    if not f: raise HTTPException(404, "Food item not found")
    if f.image_url:
        file_path = f.image_url.replace("/static/images/", f"{UPLOAD_DIR}/")
        if os.path.exists(file_path):
            os.remove(file_path)
    db.delete(f); db.commit(); return {"ok": True}
