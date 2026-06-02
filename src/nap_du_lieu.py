"""
Nạp 100 bệnh nhân mẫu vào fragment_medical và fragment_billing.
Chạy: python nap_du_lieu.py
"""
import sqlite3, random, os
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data")
os.makedirs(DATA, exist_ok=True)

DB_M = os.path.join(DATA, "medical.db")
DB_B = os.path.join(DATA, "billing.db")

HO_TEN = ["Nguyen Van An","Tran Thi Bich","Le Van Cuong","Pham Thi Dung",
           "Hoang Van Em","Vu Thi Phuong","Dang Van Giang","Bui Thi Hoa",
           "Do Van Hung","Nguyen Thi Lan","Tran Van Minh","Le Thi Ngoc"]
NHOM_MAU = ["A+","A-","B+","B-","AB+","AB-","O+","O-"]
CHAN_DOAN = [
    ("Tang huyet ap",   "Dung thuoc ha ap va thay doi loi song"),
    ("Tieu duong type 2","Lieu phap insulin va kiem soat che do an"),
    ("Hen suyen",        "Ong hit Salbutamol, tranh di nguyen"),
    ("Viem phoi",        "Khang sinh Amoxicillin va nghi ngoi"),
    ("Tram cam",         "SSRI va tri lieu tam ly"),
    ("Thieu mau",        "Bo sung sat va che do an"),
    ("Viem khop",        "Thuoc khang viem NSAID"),
    ("Suy than man",     "Thuoc uc che ACE va han che muoi"),
]
BAO_HIEM = ["Bao Viet","PVI","Manulife","AIA Viet Nam","Prudential","Dai-ichi"]
QUAN = list(range(1,13)) + ["Binh Thanh","Go Vap","Tan Binh"]

now = datetime.now().isoformat()
random.seed(42)

# ── Tạo bảng ──────────────────────────────────────────
with sqlite3.connect(DB_M) as db:
    db.execute("""CREATE TABLE IF NOT EXISTS fragment_medical (
        patient_id INTEGER PRIMARY KEY,
        full_name TEXT, date_of_birth TEXT, gender TEXT,
        blood_type TEXT, diagnosis TEXT, treatment_plan TEXT,
        last_visit_date TEXT, attending_doctor TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
    db.execute("DELETE FROM fragment_medical")
    db.commit()

with sqlite3.connect(DB_B) as db:
    db.execute("""CREATE TABLE IF NOT EXISTS fragment_billing (
        patient_id INTEGER PRIMARY KEY,
        full_name TEXT, address TEXT, phone TEXT, email TEXT,
        insurance_id TEXT, insurance_provider TEXT,
        billing_balance REAL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
    db.execute("DELETE FROM fragment_billing")
    db.commit()

# ── Sinh dữ liệu ──────────────────────────────────────
rows_m, rows_b = [], []
for i in range(1, 101):
    ten = random.choice(HO_TEN) + f" {i:03d}"
    cd, dt = random.choice(CHAN_DOAN)
    bac_si = f"BS. {random.choice(['Nguyen','Tran','Le','Pham'])} Van {chr(65+i%26)}"
    rows_m.append((
        i, ten,
        f"199{random.randint(0,9)}-{random.randint(1,12):02d}-{random.randint(1,28):02d}",
        random.choice(["Nam","Nu"]),
        random.choice(NHOM_MAU),
        cd, dt,
        f"202{random.randint(2,4)}-{random.randint(1,12):02d}-{random.randint(1,28):02d}",
        bac_si, now,
    ))
    rows_b.append((
        i, ten,
        f"{random.randint(1,999)} Nguyen Trai, Q.{random.choice(QUAN)}, TP.HCM",
        f"09{random.randint(10000000,99999999)}",
        f"bn{i:03d}@email.com",
        f"INS-{i:05d}-VN",
        random.choice(BAO_HIEM),
        round(random.uniform(0, 50_000_000), 0),
        now,
    ))

with sqlite3.connect(DB_M) as db:
    db.executemany("""INSERT INTO fragment_medical
        (patient_id,full_name,date_of_birth,gender,blood_type,
         diagnosis,treatment_plan,last_visit_date,attending_doctor,created_at)
        VALUES (?,?,?,?,?,?,?,?,?,?)""", rows_m)
    db.commit()
    c = db.execute("SELECT COUNT(*) FROM fragment_medical").fetchone()[0]
    print(f"fragment_medical : {c} ban ghi  →  {DB_M}")

with sqlite3.connect(DB_B) as db:
    db.executemany("""INSERT INTO fragment_billing
        (patient_id,full_name,address,phone,email,
         insurance_id,insurance_provider,billing_balance,created_at)
        VALUES (?,?,?,?,?,?,?,?,?)""", rows_b)
    db.commit()
    c = db.execute("SELECT COUNT(*) FROM fragment_billing").fetchone()[0]
    print(f"fragment_billing : {c} ban ghi  →  {DB_B}")

print("\nNap du lieu xong! Mo trinh duyet: http://localhost:8000/docs")
