from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import httpx
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from passlib.context import CryptContext
from pydantic import BaseModel

# DB接続設定
SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:harakou615@localhost/news_app_db"
engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
pwd_context = CryptContext(schemes=["sha256_crypt"], deprecated="auto")

# テーブル定義
class User(Base):
    __tablename__ = "users" # 前後アンダースコア2つずつ
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(100), unique=True, index=True)
    password = Column(String(255))

# 起動時にテーブルを強制作成
Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

# 送信データ用の型定義
class UserAuth(BaseModel):
    email: str
    password: str

load_dotenv()
API_KEY = os.getenv("NEWS_API_KEY")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="frontend"), name="static")

@app.post("/register")
def register(auth: UserAuth, db: Session = Depends(get_db)):
    # 重複チェック
    existing_user = db.query(User).filter(User.email == auth.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="このメールアドレスは既に登録されています")
    
    hashed_pw = pwd_context.hash(auth.password)
    new_user = User(email=auth.email, password=hashed_pw)
    db.add(new_user)
    db.commit()
    return {"message": "登録完了"}

@app.post("/login")
def login(auth: UserAuth, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == auth.email).first()
    if not user or not pwd_context.verify(auth.password, user.password):
        raise HTTPException(status_code=400, detail="メアドかパスワードが違います")
    return {"status": "ok", "email": user.email}

@app.get("/")
def index():
    return FileResponse("frontend/index.html")

@app.get("/news")
async def get_news(q: str | None = None):
    url = "https://newsapi.org/v2/everything" if q else "https://newsapi.org/v2/top-headlines"
    params = {"apiKey": API_KEY, "pageSize": 10}
    if q:
        params.update({"q": q, "language": "en"})
    else:
        params.update({"country": "us"})
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)
        return response.json()