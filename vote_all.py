import requests
import random

API_URL = "http://127.0.0.1:8000"

# Tüm öğrencileri al
response = requests.get(f"{API_URL}/all-students")
students = response.json()

print(f"📊 Toplam {len(students)} öğrenci bulundu.\n")

# Her öğrenci, kendi ekibi dışındaki TÜM ekiplere oy versin
vote_count = 0

for student in students:
    student_id = student['id']
    student_name = student['name']
    student_team = student['team_id']
    
    print(f"👤 {student_name} (Ekip {student_team}) oy veriyor...")
    
    # Diğer 7 ekibe oy ver (kendi ekibi hariç)
    for target_team in range(1, 9):  # 8 ekip var
        if target_team == student_team:
            continue  # Kendi ekibini atla
        
        # Random puanlar oluştur (75-95 arası)
        scores = {
            "1": random.randint(75, 95),  # Konuya Hakimiyet
            "2": random.randint(75, 95),  # Anlatım
            "3": random.randint(75, 95),  # Giyim
            "4": random.randint(75, 95),  # Ekip Uyumu
            "5": random.randint(75, 95),  # Görsellik
            "6": random.randint(75, 95),  # Genel Görüş
        }
        
        # Oy ver
        try:
            response = requests.post(
                f"{API_URL}/vote-detailed-student",
                params={
                    "student_id": student_id,
                    "target_team_id": target_team,
                    "scores": str(scores).replace("'", '"')
                }
            )
            
            if response.ok:
                data = response.json()
                vote_count += 1
                print(f"  ✅ Ekip {target_team}'e oy verdi (Puan: {data['total_score']:.2f})")
            else:
                error = response.json()
                print(f"  ⚠️ Ekip {target_team}'e oy verilemedi: {error['detail']}")
        
        except Exception as e:
            print(f"  ❌ Hata: {e}")

print(f"\n✅ TAMAMLANDI!")
print(f"📊 Toplam {vote_count} oy verildi!")
print(f"💡 Beklenen: {40 * 7} = 280 oy (40 öğrenci × 7 ekip)")