from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Post, User
from auth import get_current_user
from schemas import PostCreate, PostUpdate, PostRead


post_router = APIRouter(
    prefix="/posts",
    tags=["Posts"]
)


@post_router.post("/", response_model=PostRead)
def create_post(
    data: PostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    post = Post(
        title=data.title,
        content=data.content,
        owner_id=current_user.id
    )

    db.add(post)
    db.commit()
    db.refresh(post)

    return post


@post_router.get("/", response_model=list[PostRead])
def get_posts(
    db: Session = Depends(get_db)
):
    posts = db.query(Post).all()
    return posts

@post_router.get("/{post_id}", response_model=PostRead)
def get_post(
    post_id: int,
    db: Session = Depends(get_db),
    c_user = Depends(get_current_user)
):
    post = db.query(Post).filter(
        Post.id == post_id
    ).first()

    
    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    return post


@post_router.put("/{post_id}", response_model=PostRead)
def update_post(
    post_id: int,
    data: PostUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    post = db.query(Post).filter(
        Post.id == post_id
    ).first()

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    if post.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="You do not have permission"
        )

    post.title = data.title
    post.content = data.content

    db.commit()
    db.refresh(post)

    return post


@post_router.delete("/{post_id}")
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    post = db.query(Post).filter(
        Post.id == post_id
    ).first()

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    if post.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="You do not have permission"
        )

    db.delete(post)
    db.commit()

    return {
        "message": "Post deleted successfully"
    }