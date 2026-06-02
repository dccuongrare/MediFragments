"""
18 unit tests — chạy: python tests/test_bea.py
Không cần server hay database.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from algorithm.bea import (
    ThuatToanBondEnergy, run_hospital_bea,
    THUOC_TINH, TRUY_VAN,
)


class KiemThuAUM:
    def kich_thuoc_dung(self):
        bea = ThuatToanBondEnergy(TRUY_VAN, THUOC_TINH)
        aum = bea.xay_dung_aum()
        assert len(aum) == len(TRUY_VAN)
        assert all(len(r) == len(THUOC_TINH) for r in aum)

    def chi_chua_0_va_1(self):
        bea = ThuatToanBondEnergy(TRUY_VAN, THUOC_TINH)
        aum = bea.xay_dung_aum()
        assert all(v in (0,1) for r in aum for v in r)

    def q1_truy_cap_diagnosis(self):
        bea = ThuatToanBondEnergy(TRUY_VAN, THUOC_TINH)
        aum = bea.xay_dung_aum()
        assert aum[0][THUOC_TINH.index("Diagnosis")] == 1

    def q1_khong_truy_cap_address(self):
        bea = ThuatToanBondEnergy(TRUY_VAN, THUOC_TINH)
        aum = bea.xay_dung_aum()
        assert aum[0][THUOC_TINH.index("Address")] == 0

    def q3_truy_cap_insurance(self):
        bea = ThuatToanBondEnergy(TRUY_VAN, THUOC_TINH)
        aum = bea.xay_dung_aum()
        assert aum[3][THUOC_TINH.index("InsuranceID")] == 1

    def q3_khong_truy_cap_diagnosis(self):
        bea = ThuatToanBondEnergy(TRUY_VAN, THUOC_TINH)
        aum = bea.xay_dung_aum()
        assert aum[3][THUOC_TINH.index("Diagnosis")] == 0


class KiemThuAA:
    def doi_xung(self):
        bea = ThuatToanBondEnergy(TRUY_VAN, THUOC_TINH)
        aum = bea.xay_dung_aum()
        aa  = bea.tinh_aa(aum)
        n = len(THUOC_TINH)
        for i in range(n):
            for j in range(n):
                assert aa[i][j] == aa[j][i], f"Vi pham doi xung ({i},{j})"

    def duong_cheo_lon_nhat(self):
        bea = ThuatToanBondEnergy(TRUY_VAN, THUOC_TINH)
        aum = bea.xay_dung_aum()
        aa  = bea.tinh_aa(aum)
        n = len(THUOC_TINH)
        for i in range(n):
            assert aa[i][i] >= max(aa[i])

    def ai_luc_y_te_cao(self):
        bea = ThuatToanBondEnergy(TRUY_VAN, THUOC_TINH)
        aum = bea.xay_dung_aum()
        aa  = bea.tinh_aa(aum)
        dx = THUOC_TINH.index("Diagnosis")
        bs = THUOC_TINH.index("AttendingDoctor")
        bh = THUOC_TINH.index("InsuranceID")
        assert aa[dx][bs] > aa[dx][bh]

    def ai_luc_cheo_thap(self):
        bea = ThuatToanBondEnergy(TRUY_VAN, THUOC_TINH)
        aum = bea.xay_dung_aum()
        aa  = bea.tinh_aa(aum)
        dx = THUOC_TINH.index("Diagnosis")
        bh = THUOC_TINH.index("InsuranceID")
        assert aa[dx][bh] == 0


class KiemThuBEA:
    def giu_du_thuoc_tinh(self):
        bea = ThuatToanBondEnergy(TRUY_VAN, THUOC_TINH)
        aum = bea.xay_dung_aum()
        aa  = bea.tinh_aa(aum)
        sx  = bea.chay_bea(aa)
        assert set(sx) == set(THUOC_TINH)
        assert len(sx) == len(THUOC_TINH)

    def am_tang_sau_bea(self):
        kq = run_hospital_bea()
        assert kq.am_sau_bea >= kq.am_truoc_bea

    def vi_tri_tach_hop_le(self):
        kq = run_hospital_bea()
        assert 0 <= kq.vi_tri_tach < len(kq.thuoc_tinh_sap_xep) - 1


class KiemThuDieuKien:
    def tinh_day_du(self):
        kq = run_hospital_bea()
        assert set(kq.manh_1) | set(kq.manh_2) == set(THUOC_TINH)

    def pk_trong_m1(self):
        kq = run_hospital_bea()
        assert "PatientID" in kq.manh_1

    def pk_trong_m2(self):
        kq = run_hospital_bea()
        assert "PatientID" in kq.manh_2

    def tai_cau_truc(self):
        kq = run_hospital_bea()
        assert set(kq.manh_1) | set(kq.manh_2) == set(THUOC_TINH)

    def tinh_roi_rac(self):
        kq = run_hospital_bea()
        m1 = set(kq.manh_1) - {"PatientID"}
        m2 = set(kq.manh_2) - {"PatientID"}
        assert not (m1 & m2)

    def kich_thuoc_hop_ly(self):
        kq = run_hospital_bea()
        assert len(kq.manh_1) >= 2
        assert len(kq.manh_2) >= 2


class KiemThuNoidungManh:
    def y_te_trong_m1(self):
        kq = run_hospital_bea()
        assert {"Diagnosis","TreatmentPlan","AttendingDoctor"}.issubset(set(kq.manh_1))

    def thanh_toan_trong_m2(self):
        kq = run_hospital_bea()
        assert {"InsuranceID","BillingBalance"}.issubset(set(kq.manh_2))


# ── Runner ─────────────────────────────────────────────
def chay_test():
    nhom = [
        ("AUM", KiemThuAUM()),
        ("Ma tran AA", KiemThuAA()),
        ("BEA", KiemThuBEA()),
        ("Dieu kien", KiemThuDieuKien()),
        ("Noi dung manh", KiemThuNoidungManh()),
    ]
    dung = sai = 0
    print("\n" + "="*55)
    print("  BO KIEM THU MEDIFRAGMENT — BEA ALGORITHM")
    print("="*55)
    for ten, obj in nhom:
        print(f"\n  [{ten}]")
        for pt in [f for f in dir(obj) if not f.startswith("_")]:
            try:
                getattr(obj, pt)()
                print(f"    ✓  {pt.replace('_',' ')}")
                dung += 1
            except AssertionError as e:
                print(f"    ✗  {pt.replace('_',' ')} — {e}")
                sai += 1
            except Exception as e:
                print(f"    ✗  {pt.replace('_',' ')} — {type(e).__name__}: {e}")
                sai += 1
    print(f"\n  Ket qua: {dung} qua, {sai} that bai")
    print("="*55)
    return sai == 0


if __name__ == "__main__":
    ok = chay_test()
    exit(0 if ok else 1)
