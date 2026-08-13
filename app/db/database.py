from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()  # تحميل المتغيرات من ملف .env

DATABASE_URL = os.getenv("DATABASE_URL")
# 1. إنشاء الـ Engine (المحرك)
engine = create_engine(DATABASE_URL)

# 2. إنشاء مصنع الجلسات SessionMaker المرتبط بالـ Engine
SessionLocal  = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

