import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import app, get_db, Base

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(bind=engine)

def test_create_user(client):
    response = client.post("/users", json={
        "email": "test@example.com",
        "username": "testuser",
        "first_name": "Test",
        "last_name": "User"
    })
    assert response.status_code == 201
    assert response.json()["email"] == "test@example.com"

def test_get_users(client):
    response = client.get("/users")
    assert response.status_code == 200

def test_create_post(client):
   
    user_response = client.post("/users", json={
        "email": "author@example.com",
        "username": "author",
        "first_name": "Author",
        "last_name": "User"
    })
    user_id = user_response.json()["id"]
    
    response = client.post(f"/users/{user_id}/posts", json={
        "title": "Test Post",
        "content": "This is a test post"
    })
    assert response.status_code == 201
    assert response.json()["title"] == "Test Post"

def test_get_posts(client):
    response = client.get("/posts")
    assert response.status_code == 200

def test_user_not_found(client):
    response = client.get("/users/999")
    assert response.status_code == 404

def test_post_not_found(client):
    response = client.get("/posts/999")
    assert response.status_code == 404