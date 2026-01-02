import requests
import random

API_URL = "http://127.0.0.1:8000"

# Türkçe isimler
first_names = [
    "Ahmet", "Mehmet", "Ayşe", "Fatma", "Mustafa", "Elif", "Ali", "Zeynep",
    "Hasan", "Hüseyin", "Can", "Ece", "Burak", "Selin", "Emre", "Deniz",
    "Kerem", "Yağmur", "Cem", "Ezgi", "Berkay", "İrem", "Onur", "Defne",
    "Mert", "Nil", "Kaan", "Begüm", "Eren", "Melis", "Berk", "Ceren",
    "Oğuz", "Naz", "Tolga", "Sude", "Barış", "Ela", "Arda", "Duru"
]

last_names = [
    "Yılmaz", "Kaya", "Demir", "Şahin", "Çelik", "Yıldız", "Arslan", "Öztürk",
    "Aydın", "Özdemir", "Çetin", "Erdoğan", "Aksoy", "Koç", "Şen", "Polat",
    "Türk", "Güneş", "Kurt", "Acar", "Bulut", "Özkan", "Tekin", "Bayrak"
]

def create_classroom():
    """Sınıf oluştur"""
    print("\n📚 Sınıf oluşturuluyor...")
    response = requests.post(f"{API_URL}/create-classroom?name=Yazılım Mühendisliği 2024")
    if response.ok:
        data = response.json()
        print(f"✅ Sınıf oluşturuldu: ID={data['id']}, Ad={data['name']}")
        return data['id']
    else:
        print(f"❌ Sınıf oluşturulamadı: {response.text}")
        return None

def create_teams(classroom_id, num_teams=8):
    """8 ekip oluştur"""
    print(f"\n👥 {num_teams} ekip oluşturuluyor...")
    team_ids = []
    team_names = ["Ekip A", "Ekip B", "Ekip C", "Ekip D", "Ekip E", "Ekip F", "Ekip G", "Ekip H"]
    
    for i in range(num_teams):
        team_name = team_names[i]
        response = requests.post(f"{API_URL}/create-team?name={team_name}&classroom_id={classroom_id}")
        if response.ok:
            data = response.json()
            team_ids.append(data['id'])
            print(f"  ✅ {team_name} oluşturuldu (ID: {data['id']})")
        else:
            print(f"  ❌ {team_name} oluşturulamadı: {response.text}")
    
    return team_ids

def create_students(team_ids, total_students=40):
    """40 öğrenci oluştur ve ekiplere dağıt"""
    print(f"\n👤 {total_students} öğrenci oluşturuluyor...")
    students_per_team = total_students // len(team_ids)
    
    student_count = 0
    used_numbers = set()
    
    for team_idx, team_id in enumerate(team_ids):
        team_letter = chr(65 + team_idx)  # A, B, C, ...
        print(f"\n  📋 Ekip {team_letter} için öğrenciler ekleniyor...")
        
        # Her ekibe 5 öğrenci
        for i in range(students_per_team):
            # Benzersiz isim oluştur
            first_name = random.choice(first_names)
            last_name = random.choice(last_names)
            full_name = f"{first_name} {last_name}"
            
            # Benzersiz öğrenci numarası oluştur
            while True:
                student_number = f"2021{random.randint(100000, 999999)}"
                if student_number not in used_numbers:
                    used_numbers.add(student_number)
                    break
            
            # Öğrenci ekle
            response = requests.post(
                f"{API_URL}/create-student?name={full_name}&student_number={student_number}&team_id={team_id}"
            )
            
            if response.ok:
                data = response.json()
                student_count += 1
                print(f"    ✅ {student_count:2d}/40: {full_name:20s} (No: {student_number})")
            else:
                print(f"    ❌ Öğrenci eklenemedi: {response.text}")
    
    return student_count

def main():
    print("=" * 70)
    print("🎓 EKİP DEĞERLENDİRME SİSTEMİ - VERİTABANI DOLDURMA")
    print("=" * 70)
    
    # 1. Sınıf oluştur
    classroom_id = create_classroom()
    if not classroom_id:
        print("\n❌ Sınıf oluşturulamadı, işlem durduruluyor.")
        return
    
    # 2. 8 ekip oluştur
    team_ids = create_teams(classroom_id, num_teams=8)
    if not team_ids:
        print("\n❌ Ekip oluşturulamadı, işlem durduruluyor.")
        return
    
    # 3. 40 öğrenci oluştur
    total_created = create_students(team_ids, total_students=40)
    
    # Özet
    print("\n" + "=" * 70)
    print("✅ TÜM VERİLER BAŞARIYLA EKLENDİ!")
    print("=" * 70)
    print(f"\n📊 ÖZET:")
    print(f"   • 1 Sınıf: Yazılım Mühendisliği 2024 (ID: {classroom_id})")
    print(f"   • 8 Ekip: Ekip A - Ekip H (ID: {team_ids[0]} - {team_ids[-1]})")
    print(f"   • {total_created} Öğrenci (Her ekipte 5 öğrenci)")
    print(f"\n💡 Admin paneline gitmek için:")
    print(f"   http://127.0.0.1:8000/?admin=1")
    print(f"\n💡 Bir öğrenci olarak giriş yapmak için öğrenci numaralarından birini kullan")
    print(f"   (Örn: tabloda gördüğün numaralardan biri)")

if __name__ == "__main__":
    main()