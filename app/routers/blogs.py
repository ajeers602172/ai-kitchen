import os
import shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.models.user import User
from app.models.blog import Blog, BlogImage
from app.schemas.blog import BlogCreate, BlogUpdate, BlogOut
from app.config import BLOG_DIR

router = APIRouter(prefix="/blogs", tags=["blogs"])


@router.get("/", response_model=List[BlogOut])
def list_blogs(db: Session = Depends(get_db)):
    return db.query(Blog).order_by(Blog.created_at.desc()).all()


@router.get("/{blog_id}", response_model=BlogOut)
def get_blog(blog_id: int, db: Session = Depends(get_db)):
    blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    return blog


@router.post("/", response_model=BlogOut, status_code=201)
def create_blog(
    payload: BlogCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    blog = Blog(user_id=current_user.id, title=payload.title, content=payload.content)
    db.add(blog)
    db.commit()
    db.refresh(blog)
    return blog


@router.put("/{blog_id}", response_model=BlogOut)
def update_blog(
    blog_id: int,
    payload: BlogUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    if blog.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    if payload.title is not None:
        blog.title = payload.title
    if payload.content is not None:
        blog.content = payload.content
    db.commit()
    db.refresh(blog)
    return blog


@router.delete("/{blog_id}", status_code=204)
def delete_blog(
    blog_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    if blog.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    blog_img_dir = os.path.join(BLOG_DIR, str(blog_id))
    if os.path.exists(blog_img_dir):
        shutil.rmtree(blog_img_dir)
    db.delete(blog)
    db.commit()


@router.post("/{blog_id}/images", response_model=BlogOut)
async def upload_blog_image(
    blog_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    if blog.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    img_dir = os.path.join(BLOG_DIR, str(blog_id))
    os.makedirs(img_dir, exist_ok=True)
    file_path = os.path.join(img_dir, file.filename)
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)
    img_record = BlogImage(blog_id=blog_id, file_path=file_path)
    db.add(img_record)
    db.commit()
    db.refresh(blog)
    return blog
