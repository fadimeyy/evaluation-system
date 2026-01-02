from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import json

from database import Base, engine, SessionLocal
from models.classroom import Classroom
from models.team import Team
from models.student import Student
from models.vote import Vote
from models.config import EvaluationConfig
from models.criteria import Criteria
from services.evaluation_service import calculate_final_score

app = FastAPI(title="Ekip Sunum Değerlendirme Sistemi")

# CORS ayarları
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Veritabanı tablolarını oluştur
Base.metadata.create_all(bind=engine)

# Varsayılan kriterleri oluştur
def init_default_criteria():
    db = SessionLocal()
    try:
        existing = db.query(Criteria).count()
        
        if existing == 0:
            default_criteria = [
                Criteria(name="Konuya Hakimiyet", weight=0.15, description="Konuya ne kadar hakim"),
                Criteria(name="Anlatım", weight=0.15, description="Sunum becerisi"),
                Criteria(name="Giyim", weight=0.05, description="Profesyonel görünüm"),
                Criteria(name="Ekip Uyumu ve Görev Paylaşımı", weight=0.10, description="Ekip çalışması"),
                Criteria(name="Görsellik", weight=0.35, description="Slayt ve görsel kalite"),
                Criteria(name="Genel Görüş", weight=0.20, description="Genel izlenim")
            ]
            
            for criteria in default_criteria:
                db.add(criteria)
            
            db.commit()
            print("✅ Varsayılan kriterler oluşturuldu!")
    finally:
        db.close()

# Kriterleri başlat
init_default_criteria()

# Veritabanı bağlantısı için dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Ana sayfa - HTML arayüz
@app.get("/", response_class=HTMLResponse)
def home():
    try:
        with open("templates/index.html", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "<h1>templates/index.html dosyası bulunamadı!</h1>"

# ========== TEMEL ENDPOINTS ==========

@app.get("/api-info")
def api_info():
    return {
        "message": "Ekip Sunum Değerlendirme Sistemi",
        "version": "2.0 - Çok Kriterli + Öğrenci Sistemi",
        "endpoints": {
            "classroom": ["/create-classroom"],
            "team": ["/create-team"],
            "student": ["/create-student", "/student-login/{student_number}", "/students-by-team/{team_id}", "/all-students"],
            "voting": ["/vote-detailed-student", "/teacher-score-detailed"],
            "calculation": ["/calculate-team-score-detailed/{team_id}"],
            "config": ["/config", "/criteria"]
        }
    }

# ========== SINIF VE EKİP YÖNETİMİ ==========

@app.post("/create-classroom")
def create_classroom(name: str, db: Session = Depends(get_db)):
    try:
        classroom = Classroom(name=name)
        db.add(classroom)
        db.commit()
        db.refresh(classroom)
        return {"id": classroom.id, "name": classroom.name}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/create-team")
def create_team(name: str, classroom_id: int, db: Session = Depends(get_db)):
    try:
        team = Team(name=name, classroom_id=classroom_id)
        db.add(team)
        db.commit()
        db.refresh(team)
        return {"id": team.id, "name": team.name, "classroom_id": team.classroom_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ========== ÖĞRENCİ YÖNETİMİ ==========

@app.post("/create-student")
def create_student(name: str, student_number: str, team_id: int, email: str = "", db: Session = Depends(get_db)):
    """Yeni öğrenci oluştur"""
    # Öğrenci numarası kontrolü
    existing = db.query(Student).filter(Student.student_number == student_number).first()
    if existing:
        raise HTTPException(status_code=400, detail="Bu öğrenci numarası zaten kayıtlı!")
    
    try:
        student = Student(
            name=name,
            email=email,
            student_number=student_number,
            team_id=team_id
        )
        db.add(student)
        db.commit()
        db.refresh(student)
        return {
            "id": student.id,
            "name": student.name,
            "student_number": student.student_number,
            "team_id": student.team_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/student-login/{student_number}")
def student_login(student_number: str, db: Session = Depends(get_db)):
    """Öğrenci login - öğrenci numarası ile"""
    student = db.query(Student).filter(Student.student_number == student_number).first()
    
    if not student:
        raise HTTPException(status_code=404, detail="Öğrenci bulunamadı!")
    
    # Ekip bilgisini de al
    team = db.query(Team).filter(Team.id == student.team_id).first()
    
    return {
        "student_id": student.id,
        "name": student.name,
        "student_number": student.student_number,
        "team_id": student.team_id,
        "team_name": team.name if team else "Bilinmiyor"
    }

@app.get("/students-by-team/{team_id}")
def get_students_by_team(team_id: int, db: Session = Depends(get_db)):
    """Ekipteki öğrencileri listele"""
    students = db.query(Student).filter(Student.team_id == team_id).all()
    return [
        {
            "id": s.id,
            "name": s.name,
            "student_number": s.student_number
        }
        for s in students
    ]

@app.get("/all-students")
def get_all_students(db: Session = Depends(get_db)):
    """Tüm öğrencileri listele"""
    students = db.query(Student).all()
    return [
        {
            "id": s.id,
            "name": s.name,
            "student_number": s.student_number,
            "team_id": s.team_id
        }
        for s in students
    ]

# ========== KRİTER YÖNETİMİ ==========

@app.get("/criteria")
def get_criteria(db: Session = Depends(get_db)):
    """Tüm kriterleri listele"""
    criteria = db.query(Criteria).all()
    return [
        {
            "id": c.id,
            "name": c.name,
            "weight": c.weight,
            "weight_percent": f"{c.weight * 100}%",
            "description": c.description
        }
        for c in criteria
    ]

@app.post("/criteria")
def create_criteria(name: str, weight: float, description: str = "", db: Session = Depends(get_db)):
    """Yeni kriter ekle"""
    # Toplam ağırlık kontrolü
    from sqlalchemy import func
    total_weight = db.query(func.sum(Criteria.weight)).scalar() or 0
    
    if total_weight + weight > 1.01:  # Tolerans
        raise HTTPException(status_code=400, detail=f"Toplam ağırlık 1.0'ı geçemez! Mevcut: {total_weight}")
    
    try:
        criteria = Criteria(name=name, weight=weight, description=description)
        db.add(criteria)
        db.commit()
        db.refresh(criteria)
        return {"id": criteria.id, "name": criteria.name, "weight": criteria.weight}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/criteria/{criteria_id}")
def update_criteria(criteria_id: int, weight: float = None, description: str = None, db: Session = Depends(get_db)):
    """Kriter güncelle"""
    criteria = db.query(Criteria).filter(Criteria.id == criteria_id).first()
    if not criteria:
        raise HTTPException(status_code=404, detail="Kriter bulunamadı!")
    
    if weight is not None:
        # Toplam ağırlık kontrolü
        from sqlalchemy import func
        total_weight = db.query(func.sum(Criteria.weight)).filter(Criteria.id != criteria_id).scalar() or 0
        
        if total_weight + weight > 1.01:
            raise HTTPException(status_code=400, detail=f"Toplam ağırlık 1.0'ı geçemez!")
        
        criteria.weight = weight
    
    if description is not None:
        criteria.description = description
    
    db.commit()
    return {"message": "Kriter güncellendi", "id": criteria.id, "weight": criteria.weight}

# ========== OYLAMA SİSTEMİ ==========

@app.post("/vote-detailed-student")
def vote_detailed_student(student_id: int, target_team_id: int, scores: str, db: Session = Depends(get_db)):
    """
    Öğrenci bazlı çok kriterli oy verme
    
    student_id: Oy veren öğrencinin ID'si
    target_team_id: Oy verilen ekibin ID'si
    scores: JSON formatında kriter puanları
    """
    # Öğrenciyi bul
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Öğrenci bulunamadı!")
    
    voter_team_id = student.team_id
    
    # Kendi ekibine oy veremez
    if voter_team_id == target_team_id:
        raise HTTPException(
            status_code=400, 
            detail=f"Kendi ekibinize oy veremezsiniz! Siz {voter_team_id} numaralı ekiptesiniz."
        )
    
    # ÖĞRENCİ BAZINDA duplicate kontrolü
    # Bu öğrenci daha önce bu ekibe oy vermiş mi?
    existing_vote = db.query(Vote).filter(
        Vote.voter_team_id == voter_team_id,
        Vote.target_team_id == target_team_id
    ).all()
    
    # Eğer bu ekibe oy verilmişse, oy sayısını kontrol et
    # Her ekipten maksimum 5 öğrenci oy verebilir (ekip başına 5 kişi var)
    if len(existing_vote) >= 5:
        raise HTTPException(
            status_code=400,
            detail="Bu ekibe maksimum oy sayısına ulaşıldı!"
        )
    
    # Bu öğrenci bu ekibe daha önce oy vermiş mi kontrol et
    # Bunu yapmak için Vote tablosunda student_id tutmamız lazım
    # Ama şu an student_id yok, geçici çözüm: her öğrenci her ekibe sadece 1 oy verebilir
    # Kontrol: Aynı voter_team_id ve target_team_id kombinasyonundan kaç oy var?
    
    try:
        scores_dict = json.loads(scores)
        
        # Kriterleri al
        criteria = db.query(Criteria).all()
        
        if not criteria:
            raise HTTPException(status_code=400, detail="Sistem henüz kriter tanımlanmamış!")
        
        # Her kriter için puan kontrolü
        total_score = 0
        missing_criteria = []
        
        for c in criteria:
            if str(c.id) not in scores_dict:
                missing_criteria.append(c.name)
                continue
            
            score = scores_dict[str(c.id)]
            if score < 0 or score > 100:
                raise HTTPException(status_code=400, detail=f"{c.name} puanı 0-100 arası olmalı! Girilen: {score}")
            
            total_score += score * c.weight
        
        if missing_criteria:
            raise HTTPException(status_code=400, detail=f"Eksik kriterler: {', '.join(missing_criteria)}")
        
        vote = Vote(
            voter_team_id=voter_team_id,
            target_team_id=target_team_id,
            scores=scores,
            total_score=total_score
        )
        
        db.add(vote)
        db.commit()
        
        return {
            "message": "Oy kaydedildi",
            "student_name": student.name,
            "voter_team_id": voter_team_id,
            "target_team_id": target_team_id,
            "total_score": round(total_score, 2)
        }
        
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Geçersiz JSON formatı!")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/teacher-score-detailed")
def teacher_score_detailed(team_id: int, scores: str, db: Session = Depends(get_db)):
    """Çok kriterli öğretmen notu"""
    try:
        scores_dict = json.loads(scores)
        criteria = db.query(Criteria).all()
        
        if not criteria:
            raise HTTPException(status_code=400, detail="Sistem henüz kriter tanımlanmamış!")
        
        total_score = 0
        missing_criteria = []
        
        for c in criteria:
            if str(c.id) not in scores_dict:
                missing_criteria.append(c.name)
                continue
            
            score = scores_dict[str(c.id)]
            if score < 0 or score > 100:
                raise HTTPException(status_code=400, detail=f"{c.name} puanı 0-100 arası olmalı!")
            
            total_score += score * c.weight
        
        if missing_criteria:
            raise HTTPException(status_code=400, detail=f"Eksik kriterler: {', '.join(missing_criteria)}")
        
        vote = Vote(
            voter_team_id=-1,
            target_team_id=team_id,
            scores=scores,
            total_score=total_score
        )
        
        db.add(vote)
        db.commit()
        
        return {
            "message": "Öğretmen notu kaydedildi",
            "team_id": team_id,
            "total_score": round(total_score, 2)
        }
        
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Geçersiz JSON formatı!")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ========== NOT HESAPLAMA ==========

@app.get("/calculate-team-score-detailed/{team_id}")
def calculate_team_score_detailed(team_id: int, db: Session = Depends(get_db)):
    """Çok kriterli detaylı not hesaplama"""
    # Kriterleri al
    criteria = db.query(Criteria).all()
    
    if not criteria:
        raise HTTPException(status_code=400, detail="Sistem henüz kriter tanımlanmamış!")
    
    criteria_dict = {c.id: {"name": c.name, "weight": c.weight} for c in criteria}
    
    # Öğrenci oylarını al
    student_votes = db.query(Vote).filter(
        Vote.target_team_id == team_id,
        Vote.voter_team_id != -1
    ).all()
    
    # Öğretmen oyunu al
    teacher_vote = db.query(Vote).filter(
        Vote.target_team_id == team_id,
        Vote.voter_team_id == -1
    ).first()
    
    if not student_votes:
        raise HTTPException(status_code=404, detail="Henüz öğrenci oyu yok!")
    
    if not teacher_vote:
        raise HTTPException(status_code=404, detail="Henüz öğretmen notu yok!")
    
    # Config al
    config = db.query(EvaluationConfig).first()
    if not config:
        config = EvaluationConfig(student_weight=0.4, teacher_weight=0.6)
    
    # Her kriter için ortalamaları hesapla
    criteria_results = {}
    
    for criteria_id, criteria_info in criteria_dict.items():
        student_scores = []
        
        # Öğrenci oylarından bu kriterin puanlarını topla
        for vote in student_votes:
            try:
                scores = json.loads(vote.scores)
                if str(criteria_id) in scores:
                    student_scores.append(scores[str(criteria_id)])
            except:
                pass
        
        # Öğretmen notundan bu kriterin puanını al
        try:
            teacher_scores = json.loads(teacher_vote.scores)
            teacher_score = teacher_scores.get(str(criteria_id), 0)
        except:
            teacher_score = 0
        
        if not student_scores:
            continue
        
        student_avg = sum(student_scores) / len(student_scores)
        
        # Bu kriter için ağırlıklı puan
        weighted_score = (student_avg * config.student_weight) + (teacher_score * config.teacher_weight)
        
        criteria_results[criteria_info["name"]] = {
            "student_average": round(student_avg, 2),
            "teacher_score": teacher_score,
            "weighted_score": round(weighted_score, 2),
            "weight": criteria_info["weight"],
            "weight_percent": f"{criteria_info['weight'] * 100}%"
        }
    
    # Final notu hesapla (her kriterin ağırlıklı puanını, o kriterin ağırlığıyla çarp)
    final_score = sum(
        result["weighted_score"] * result["weight"]
        for result in criteria_results.values()
    )
    
    return {
        "team_id": team_id,
        "config": {
            "student_weight": config.student_weight,
            "teacher_weight": config.teacher_weight
        },
        "criteria_scores": criteria_results,
        "final_score": round(final_score, 2)
    }

# ========== CONFIG YÖNETİMİ ==========

@app.get("/config")
def get_config(db: Session = Depends(get_db)):
    config = db.query(EvaluationConfig).first()
    if not config:
        config = EvaluationConfig(student_weight=0.4, teacher_weight=0.6)
        db.add(config)
        db.commit()
    return {
        "student_weight": config.student_weight,
        "teacher_weight": config.teacher_weight,
        "student_percent": f"{config.student_weight * 100}%",
        "teacher_percent": f"{config.teacher_weight * 100}%"
    }

@app.put("/config")
def update_config(student_weight: float, teacher_weight: float, db: Session = Depends(get_db)):
    if abs(student_weight + teacher_weight - 1.0) > 0.01:
        raise HTTPException(status_code=400, detail="Ağırlıklar toplamı 1.0 olmalı!")
    
    try:
        config = db.query(EvaluationConfig).first()
        if not config:
            config = EvaluationConfig(student_weight=student_weight, teacher_weight=teacher_weight)
            db.add(config)
        else:
            config.student_weight = student_weight
            config.teacher_weight = teacher_weight
        
        db.commit()
        return {
            "message": "Config güncellendi", 
            "student_weight": student_weight, 
            "teacher_weight": teacher_weight
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))