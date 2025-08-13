"""
FastAPI Blog API 
"""
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import sessionmaker, Session, relationship, joinedload
from fastapi import FastAPI, HTTPException, status, Depends
from pydantic import BaseModel, EmailStr
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship
from datetime import datetime
from typing import List, Optional
import pandas as pd
import os

# Database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./blog.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Models
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    username = Column(String, unique=True, index=True)
    first_name = Column(String)
    last_name = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    posts = relationship("Post", back_populates="author", cascade="all, delete-orphan")

class Post(Base):
    __tablename__ = "posts"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    content = Column(Text)
    author_id = Column(Integer, ForeignKey("users.id"))
    is_published = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    author = relationship("User", back_populates="posts")

# Pydantic models for input validation
class UserCreate(BaseModel):
    email: EmailStr
    username: str
    first_name: str
    last_name: str
    is_active: bool = True

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    is_active: Optional[bool] = None

class PostCreate(BaseModel):
    title: str
    content: str
    is_published: bool = False

class PostUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    is_published: Optional[bool] = None

# Create FastAPI app
app = FastAPI(title="Blog API", version="1.0.0")

@app.get("/")
def read_root():
    """Welcome endpoint"""
    return PlainTextResponse(
        "Welcome to the BLOG API\n"
        "Pour accéder à la documentation : https://blog-api-456471719039.us-central1.run.app/docs\n"
        "Users : https://blog-api-456471719039.us-central1.run.app/users\n"
        "Posts : https://blog-api-456471719039.us-central1.run.app/posts"
    )



# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Initialize database and load  data
def init_database():
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # Check if data already exists
        if db.query(User).first():
            return
        
        users_file =  "users.csv"
        posts_file =  "posts.csv"
        
        if os.path.exists(users_file):
           
            users_df = pd.read_csv(users_file)
                
            for _, row in users_df.iterrows():
                user = User(
                    email=row['email'],
                    username=row['username'],
                    first_name=row['first_name'],
                    last_name=row['last_name'],
                    is_active=row.get('is_active', True)
                )
                db.add(user)
            db.commit()
            
        if os.path.exists(posts_file):
           
            posts_df = pd.read_csv(posts_file)
                
            for _, row in posts_df.iterrows():
                post = Post(
                    title=row['title'],
                    content=row['content'],
                    author_id=row['author_id'],
                    is_published=row.get('is_published', False)
                )
                db.add(post)
            db.commit()
            
    except Exception as e:
        print(f"Error loading data: {e}")
        db.rollback()
        raise  
        
    finally:
        db.close()

# Initialize on startup
@app.on_event("startup")
def startup_event():
    init_database()

# User endpoints
@app.get("/users")
def list_users(db: Session = Depends(get_db)):
    """List users"""
    users = db.query(User).all()
    return users

@app.post("/users", status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """Create a new user"""
    # Check if user exists
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    if db.query(User).filter(User.username == user.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")
    
    db_user = User(
        email=user.email,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name,
        is_active=user.is_active
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.get("/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get user details including their posts"""
    user = db.query(User).options(joinedload(User.posts)).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.put("/users/{user_id}")
def update_user(user_id: int, user_update: UserUpdate, db: Session = Depends(get_db)):
    """Update user information"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    update_data = user_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    return user

@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    """Delete user"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db.delete(user)
    db.commit()

# Post endpoints
@app.get("/posts")
def list_posts(skip: int = 0, limit: int = 20, author_id: Optional[int] = None, db: Session = Depends(get_db)):
    """List posts with pagination and filtering options"""
    query = db.query(Post)
    
    if author_id:
        query = query.filter(Post.author_id == author_id)
    
    posts = query.offset(skip).limit(limit).all()
    return posts

@app.post("/users/{user_id}/posts", status_code=status.HTTP_201_CREATED)
def create_post(user_id: int, post: PostCreate, db: Session = Depends(get_db)):
    """Create a post for a specific user"""
    # Check if user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db_post = Post(
        title=post.title,
        content=post.content,
        author_id=user_id,
        is_published=post.is_published
    )
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post

@app.get("/posts/{post_id}")
def get_post(post_id: int, db: Session = Depends(get_db)):
    """Get specific post details"""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post

@app.put("/posts/{post_id}")
def update_post(post_id: int, post_update: PostUpdate, db: Session = Depends(get_db)):
    """Update post"""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    update_data = post_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(post, field, value)
    
    db.commit()
    db.refresh(post)
    return post

@app.delete("/posts/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(post_id: int, db: Session = Depends(get_db)):
    """Delete post"""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    db.delete(post)
    db.commit()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)