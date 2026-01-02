from sqlalchemy import Column, Integer, String, Float
from database import Base

class Criteria(Base):
    __tablename__ = "criteria"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)  # Konuya Hakimiyet
    weight = Column(Float, nullable=False)  # 0.15 (yani %15)
    description = Column(String)  # Opsiyonel açıklama