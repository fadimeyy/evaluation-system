from sqlalchemy import Column, Integer, String, ForeignKey
from database import Base

class Student(Base):
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String)  # Opsiyonel
    student_number = Column(String, unique=True, nullable=False)  # Öğrenci numarası
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)