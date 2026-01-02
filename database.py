from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# SQLite veritabanı dosyası
DATABASE_URL = "sqlite:///./evaluation.db"

# Engine oluştur
engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False}
)

# Session oluşturma
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base sınıfı - tüm modeller bundan türeyecek
Base = declarative_base()