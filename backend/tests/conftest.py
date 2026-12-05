import os
from pathlib import Path
import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine,text
from sqlalchemy.orm import sessionmaker
from app.config import settings
from app.database import get_db
from app.main import create_app
from app.security import create_access_token,hash_password
from app.models import User
TEST_URL=settings.test_database_url
engine=create_engine(TEST_URL,pool_pre_ping=True)
TestingSession=sessionmaker(bind=engine,autoflush=False,expire_on_commit=False)
@pytest.fixture(scope="session",autouse=True)
def migrate_database():
    os.environ["DATABASE_URL"]=TEST_URL;config=Config(str(Path(__file__).parents[1]/"alembic.ini"));command.upgrade(config,"head")
    yield
    command.downgrade(config,"base");engine.dispose()
@pytest.fixture(autouse=True)
def clean_database():
    with engine.begin() as conn: conn.execute(text("TRUNCATE TABLE bookings, slots, services, users RESTART IDENTITY CASCADE"))
    yield
@pytest.fixture
def db():
    session=TestingSession()
    try: yield session
    finally: session.close()
@pytest.fixture
def client(db):
    app=create_app()
    def override_db(): yield db
    app.dependency_overrides[get_db]=override_db
    with TestClient(app) as c: yield c
    app.dependency_overrides.clear()
@pytest.fixture
def make_user(db):
    def _make(email="user@example.com",role="user",password="ValidPass123"):
        user=User(email=email,full_name="Test User",password_hash=hash_password(password),role=role);db.add(user);db.commit();db.refresh(user);return user
    return _make
@pytest.fixture
def token_for(): return lambda user:create_access_token(user.id)
