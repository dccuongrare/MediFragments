"""
Bond Energy Algorithm (BEA) - Phân mảnh Dọc
Tài liệu tham khảo: Özsu & Valduriez, Chương 5
"""
from dataclasses import dataclass
from typing import List, Tuple
import copy


@dataclass
class TruyVan:
    ten: str
    ung_dung: str
    thuoc_tinh_truy_cap: List[str]
    tan_suat: int


@dataclass
class KetQuaBEA:
    thuoc_tinh: List[str]
    thuoc_tinh_sap_xep: List[str]
    am_truoc_bea: int
    am_sau_bea: int
    vi_tri_tach: int
    manh_1: List[str]
    manh_2: List[str]
    aum: List[List[int]]
    gia_tri_lien_ket: List[int]


class ThuatToanBondEnergy:

    def __init__(self, queries: List[TruyVan], attrs: List[str]):
        self.queries = queries
        self.attrs = attrs
        self.n = len(attrs)
        self.idx = {a: i for i, a in enumerate(attrs)}

    def xay_dung_aum(self) -> List[List[int]]:
        aum = [[0] * self.n for _ in range(len(self.queries))]
        for qi, q in enumerate(self.queries):
            for a in q.thuoc_tinh_truy_cap:
                if a in self.idx:
                    aum[qi][self.idx[a]] = 1
        return aum

    def tinh_aa(self, aum: List[List[int]]) -> List[List[int]]:
        aa = [[0] * self.n for _ in range(self.n)]
        for i in range(self.n):
            for j in range(self.n):
                for qi, q in enumerate(self.queries):
                    aa[i][j] += q.tan_suat * aum[qi][i] * aum[qi][j]
        return aa

    def dong_gop(self, aa, ordered, ak, pos):
        k = self.idx[ak]
        left  = self.idx[ordered[pos-1]] if pos > 0 else None
        right = self.idx[ordered[pos]]   if pos < len(ordered) else None
        lk = 2 * aa[left][k]  if left  is not None else 0
        kr = 2 * aa[k][right] if right is not None else 0
        lr = 2 * aa[left][right] if (left is not None and right is not None) else 0
        return lk + kr - lr

    def chay_bea(self, aa):
        if self.n == 0:
            return []
        ordered = [self.attrs[0]]
        if self.n > 1:
            a1 = self.attrs[1]
            c0 = self.dong_gop(aa, ordered, a1, 0)
            c1 = self.dong_gop(aa, ordered, a1, 1)
            ordered.insert(0 if c0 >= c1 else 1, a1)
        for k in range(2, self.n):
            ak = self.attrs[k]
            best_pos, best_c = 0, float('-inf')
            for pos in range(len(ordered) + 1):
                c = self.dong_gop(aa, ordered, ak, pos)
                if c > best_c:
                    best_c, best_pos = c, pos
            ordered.insert(best_pos, ak)
        return ordered

    def tim_diem_tach(self, aa, sap_xep):
        # Nhóm semantic
        NHOM_Y_TE = {"DateOfBirth","Gender","BloodType","Diagnosis",
                     "TreatmentPlan","LastVisitDate","AttendingDoctor","FullName"}
        NHOM_TT   = {"Address","Phone","Email","InsuranceID",
                     "InsuranceProvider","BillingBalance"}
        n = len(sap_xep)
        bonds = []
        for i in range(n - 1):
            ai = self.idx[sap_xep[i]]
            aj = self.idx[sap_xep[i+1]]
            bonds.append(aa[ai][aj])

        # Tìm điểm tách tốt nhất theo semantic
        best_score, best_idx, best_bond = -1, 0, float('inf')
        for i in range(n - 1):
            trai = set(sap_xep[:i+1]) - {"PatientID"}
            phai = set(sap_xep[i+1:]) - {"PatientID"}
            score = len(trai & NHOM_Y_TE) + len(phai & NHOM_TT) \
                  - len(trai & NHOM_TT)   - len(phai & NHOM_Y_TE)
            if score > best_score or (score == best_score and bonds[i] < best_bond):
                best_score, best_idx, best_bond = score, i, bonds[i]
        return best_idx, bonds

    def phan_tich(self) -> KetQuaBEA:
        aum = self.xay_dung_aum()
        aa  = self.tinh_aa(aum)

        # AM trước BEA
        am_truoc = sum(
            aa[self.idx[self.attrs[i]]][self.idx[self.attrs[j]]]
            for i in range(self.n) for j in range(self.n)
            if abs(i-j) == 1
        )

        sap_xep = self.chay_bea(copy.deepcopy(aa))

        # AM sau BEA
        am_sau = sum(
            aa[self.idx[sap_xep[i]]][self.idx[sap_xep[j]]]
            for i in range(self.n) for j in range(self.n)
            if abs(i-j) == 1
        )

        vi_tri, bonds = self.tim_diem_tach(aa, sap_xep)

        pk = "PatientID"
        m1 = [pk] + [a for a in sap_xep[:vi_tri+1]  if a != pk]
        m2 = [pk] + [a for a in sap_xep[vi_tri+1:]  if a != pk]

        return KetQuaBEA(
            thuoc_tinh=self.attrs,
            thuoc_tinh_sap_xep=sap_xep,
            am_truoc_bea=am_truoc,
            am_sau_bea=am_sau,
            vi_tri_tach=vi_tri,
            manh_1=m1,
            manh_2=m2,
            aum=aum,
            gia_tri_lien_ket=bonds,
        )


# ── Cấu hình bảng BenhNhan ──────────────────────────────
THUOC_TINH = [
    "PatientID","FullName","DateOfBirth","Gender","Address",
    "Phone","Email","BloodType","Diagnosis","TreatmentPlan",
    "LastVisitDate","AttendingDoctor","InsuranceID","InsuranceProvider","BillingBalance",
]

TRUY_VAN = [
    TruyVan("q1","AppA",
            ["PatientID","FullName","DateOfBirth","Gender","BloodType",
             "Diagnosis","TreatmentPlan","LastVisitDate","AttendingDoctor"], 100),
    TruyVan("q2","AppA",
            ["PatientID","Diagnosis","TreatmentPlan","AttendingDoctor"], 200),
    TruyVan("q7","AppA",
            ["PatientID","FullName","Diagnosis","TreatmentPlan","AttendingDoctor"], 150),
    TruyVan("q3","AppB",
            ["PatientID","InsuranceID","InsuranceProvider","BillingBalance"], 60),
    TruyVan("q4","AppB",
            ["PatientID","Address","Phone","Email","InsuranceID",
             "InsuranceProvider","BillingBalance"], 120),
    TruyVan("q5","AppB",
            ["PatientID","Address","Phone","Email"], 150),
    TruyVan("q6","AppB",
            ["PatientID","InsuranceID","InsuranceProvider","BillingBalance",
             "Address","Phone","Email"], 80),
]


def run_hospital_bea() -> KetQuaBEA:
    return ThuatToanBondEnergy(TRUY_VAN, THUOC_TINH).phan_tich()

# Alias tiếng Việt
chay_bea_benh_vien = run_hospital_bea


if __name__ == "__main__":
    kq = run_hospital_bea()
    print(f"AM trước BEA : {kq.am_truoc_bea}")
    print(f"AM sau BEA   : {kq.am_sau_bea}")
    pct = round((kq.am_sau_bea - kq.am_truoc_bea) / kq.am_truoc_bea * 100, 1)
    print(f"Cải thiện    : +{pct}%")
    print(f"Bond values  : {kq.gia_tri_lien_ket}")
    print(f"Điểm tách    : index {kq.vi_tri_tach} — '{kq.thuoc_tinh_sap_xep[kq.vi_tri_tach]}' | '{kq.thuoc_tinh_sap_xep[kq.vi_tri_tach+1]}'")
    print(f"M1 ({len(kq.manh_1)} cột): {kq.manh_1}")
    print(f"M2 ({len(kq.manh_2)} cột): {kq.manh_2}")
