from sqlalchemy import Column, Integer, String, ForeignKey, Float, Text
from database import Base

class Vote(Base):
    __tablename__ = "votes"
    
    id = Column(Integer, primary_key=True, index=True)
    voter_team_id = Column(Integer)  # -1 ise öğretmen oyu
    target_team_id = Column(Integer, nullable=False)
    
    # Her kriter için ayrı puanlar (JSON formatında saklayacağız)
    scores = Column(Text)  # JSON: {"1": 85, "2": 90, ...} criteria_id: score
    
    # Genel not (opsiyonel - hesaplanacak)
    total_score = Column(Float)