# MediFragment 🏥

> **Phân mảnh Dọc Hồ sơ Bệnh nhân sử dụng Thuật toán Bond Energy Algorithm (BEA)**
> Môn học: Cơ sở Dữ liệu Phân tán | Lý thuyết: Özsu & Valduriez, Chương 5

---

## Giới thiệu

MediFragment triển khai **Phân mảnh Dọc (Vertical Fragmentation)** trên bảng `BenhNhan` gồm 15 thuộc tính. Hệ thống tách bảng thành 2 mảnh phục vụ 2 ứng dụng khác nhau:

| Mảnh | Site | Cổng | Phục vụ | Số cột |
|------|------|------|---------|--------|
| **M1 — Y tế** | Site 1 | 8001 | Nhân viên Y tế (App A) | 9 cột |
| **M2 — Thanh toán** | Site 2 | 8002 | Phòng Thanh toán (App B) | 8 cột |

**Site 0 — Coordinator** (cổng 8000) lưu danh mục toàn cục và định tuyến truy vấn.

---

## Kết quả BEA

| Chỉ số | Giá trị |
|--------|---------|
| AM trước BEA | 4.840 |
| AM sau BEA | **7.540 (+55,8%)** |
| Bond tại điểm tách (index 8) | 350 (nhỏ nhất) |
| Unit tests | **21/21 qua** |

---

## Yêu cầu

- **Python 3.11+** — kiểm tra: `python --version`
- **Windows 10/11**
- Không cần Docker, không cần PostgreSQL

---

## Cài đặt (chạy 1 lần duy nhất)

Mở PowerShell, chạy lệnh sau:

```powershell
python -m pip install fastapi "uvicorn[standard]" sqlalchemy aiosqlite pydantic httpx
```

---

## Cách chạy hệ thống

> ⚠️ **Quan trọng:** Phải chạy đúng thứ tự — Site 1 → Site 2 → Coordinator → Nạp dữ liệu.
> Mỗi lệnh chạy trong **1 cửa sổ PowerShell riêng biệt**.
> Thay `C:\Users\Atomis\Downloads\MediFragment` bằng đường dẫn thực tế trên máy bạn.

---

### Cửa sổ 1 — Site Y tế (Site 1)

```powershell
cd C:\Users\Atomis\Downloads\MediFragment\src
$env:SITE_ROLE="medical"
python -m uvicorn api.medical_site:app --port 8001 --reload
```

Chờ thấy dòng: `Application startup complete.` rồi mới mở cửa sổ tiếp theo.

---

### Cửa sổ 2 — Site Thanh toán (Site 2)

```powershell
cd C:\Users\Atomis\Downloads\MediFragment\src
$env:SITE_ROLE="billing"
python -m uvicorn api.billing_site:app --port 8002 --reload
```

Chờ thấy dòng: `Application startup complete.`

---

### Cửa sổ 3 — Coordinator (Site 0)

```powershell
cd C:\Users\Atomis\Downloads\MediFragment\src
$env:SITE_ROLE="coordinator"
python -m uvicorn api.coordinator:app --port 8000 --reload
```

---

### Cửa sổ 4 — Nạp dữ liệu mẫu (chạy 1 lần)

```powershell
cd C:\Users\Atomis\Downloads\MediFragment\src
python nap_du_lieu.py
```

Kết quả mong đợi:
```
fragment_medical : 100 ban ghi  →  ...data\medical.db
fragment_billing : 100 ban ghi  →  ...data\billing.db
Nap du lieu xong! Mo trinh duyet: http://localhost:8000/docs
```

---

## Kiểm tra hoạt động

Mở trình duyệt, truy cập các địa chỉ sau:

| Địa chỉ | Mô tả |
|---------|-------|
| http://localhost:8000/docs | **Swagger UI** — giao diện test toàn bộ API |
| http://localhost:8000/patients/1 | Hồ sơ đầy đủ (Coordinator JOIN M1+M2) |
| http://localhost:8000/patients/medical/1 | Chỉ dữ liệu Y tế (Mảnh M1) |
| http://localhost:8000/patients/billing/1 | Chỉ dữ liệu Thanh toán (Mảnh M2) |
| http://localhost:8000/bea/matrix | Kết quả phân tích BEA đầy đủ |
| http://localhost:8000/catalog | Danh mục mảnh toàn cục |
| http://localhost:8000/health | Trạng thái Coordinator |
| http://localhost:8001/health | Trạng thái Site 1 |
| http://localhost:8002/health | Trạng thái Site 2 |

---

## Failure Scenario — "Điều gì xảy ra khi tắt Site 1?"

### Bước 1: Tắt Site Y tế
Nhấn `Ctrl+C` trong **Cửa sổ 1** (đang chạy Site Y tế).

### Bước 2: Kiểm tra từng trường hợp

```
✅ http://localhost:8000/patients/billing/1
   → 200 OK — Phòng Thanh toán vẫn hoạt động bình thường
   → Mảnh M2 hoàn toàn độc lập với Site 1

❌ http://localhost:8000/patients/medical/1
   → 503 Service Unavailable
   → "⚠️ Site Y tế (Site 1) đang NGỪNG HOẠT ĐỘNG"

⚠️  http://localhost:8000/patients/1
   → 200 OK với dữ liệu M2 + trường "_canh_bao"
   → Partial failure tolerance
```

### Bước 3: Khởi động lại Site 1
Chạy lại lệnh ở Cửa sổ 1. Sau khi thấy `Application startup complete`, hệ thống phục hồi hoàn toàn.

---

## Chạy kiểm thử (không cần server)

```powershell
cd C:\Users\Atomis\Downloads\MediFragment
python tests\test_bea.py
```

Kết quả mong đợi:
```
=== BO KIEM THU MEDIFRAGMENT — BEA ALGORITHM ===

  [AUM]
    ✓  kich thuoc dung
    ✓  chi chua 0 va 1
    ...

  Ket qua: 21 qua, 0 that bai
```

---

## Cấu trúc thư mục

```
MediFragment/
├── src/
│   ├── algorithm/
│   │   └── bea.py              # Bond Energy Algorithm — Python thuần, không thư viện ngoài
│   ├── api/
│   │   ├── coordinator.py      # Site 0 — Danh mục toàn cục, định tuyến, JOIN
│   │   ├── medical_site.py     # Site 1 — Mảnh M1 (9 cột Y tế)
│   │   └── billing_site.py     # Site 2 — Mảnh M2 (8 cột Thanh toán)
│   ├── database/
│   │   └── db.py               # SQLAlchemy async + SQLite (SITE_ROLE pattern)
│   └── nap_du_lieu.py          # Nạp 100 bệnh nhân mẫu tiếng Việt
├── tests/
│   └── test_bea.py             # 21 unit tests — AUM, AA, BEA, 3 điều kiện Özsu
├── data/                       # Tự tạo khi chạy lần đầu
│   ├── medical.db              # Mảnh M1
│   ├── billing.db              # Mảnh M2
│   └── coordinator.db          # Global catalog
├── scripts/                    # File .bat chạy 1-click trên Windows
├── README.md
└── requirements.txt
```

---

## API Endpoints

| Method | Endpoint | Mô tả |
|--------|----------|-------|
| GET | `/patients/{id}` | Hồ sơ đầy đủ — JOIN M1 + M2 |
| GET | `/patients/medical/{id}` | Chỉ dữ liệu Y tế — Mảnh M1 |
| GET | `/patients/billing/{id}` | Chỉ dữ liệu Thanh toán — Mảnh M2 |
| POST | `/patients/` | Tạo bệnh nhân mới — ghi đồng thời M1 và M2 |
| GET | `/bea/matrix` | Kết quả phân tích BEA (AM, split point, fragments) |
| GET | `/catalog` | Danh mục mảnh toàn cục |
| GET | `/health` | Kiểm tra trạng thái site |

---

## Lý thuyết áp dụng

| Khái niệm | Tham chiếu Özsu & Valduriez |
|-----------|----------------------------|
| Vertical Fragmentation | §5.3 |
| Attribute Usage Matrix (AUM) | §5.3.2, Definition 5.12 |
| Affinity formula aff(Ai, Aj) | §5.3.2, Equation 5.5 |
| Bond Energy Algorithm | §5.3.2, Algorithm 5.2 |
| 3 Correctness Conditions | §5.3.1 (Completeness, Reconstruction, Disjointness) |
| Data Allocation | §12.1 — Non-replicated Allocation |
| Partial Failure Tolerance | §15.2 — Site Failures |

---

*MediFragment | Đồ án Cơ sở Dữ liệu Phân tán | Đỗ Cao Cường | N23DCCN007*