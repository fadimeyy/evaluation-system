from sqlalchemy import Column, Integer, Float
from database import Base

class EvaluationConfig(Base):
    __tablename__ = "config"
    
    id = Column(Integer, primary_key=True, index=True)
    student_weight = Column(Float, default=0.4)
    teacher_weight = Column(Float, default=0.6)