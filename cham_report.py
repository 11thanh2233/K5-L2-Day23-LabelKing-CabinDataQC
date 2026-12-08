"""cham_report.py — đối chiếu report.csv của bạn với đáp án lô luyện.

Chạy:  python cham_report.py report.csv luyen/dap_an_CAB-L01.csv
In ra: lỗi thật bắt được / bỏ lọt (recall), cờ đúng / cờ nhầm (precision),
       và những ca HỢP LỆ mà script của bạn đã cờ nhầm.

Quy tắc khớp một cờ với một dòng đáp án (cùng phan):
  dms : cùng clip; khoảng frame giao nhau (nới ±3 frame). Cờ cấp clip (vi_tri trống)
        khớp các lỗi về sự kiện của clip đó.
  oms : cùng image_id; vi_tri "ann=..." có ít nhất một mã trùng.
  hoso: doi_tuong của cờ (file, consent_id hoặc person_id) nằm trong danh sách đáp án và
        vi_tri ghi đúng cột liên quan (file, ghi_chu, consent_id, split);
        ô ma trận: doi_tuong = ma_tran, vi_tri = "<phu_kien>|<light>".
"""
import csv, sys
from collections import defaultdict

SU_KIEN_CAP_CLIP = {"nham_khong_su_kien", "su_kien_qua_ngan", "chong_lan", "ngap_bo_sot", "ngap_lech", "end_nho_hon_start"}

def khoang(s):
    s = (s or "").strip()
    if not s or "-" not in s and not s.isdigit():
        return None
    if s.isdigit():
        return int(s), int(s)
    a, b = s.split("-")[:2]
    a, b = int(a), int(b)
    return min(a, b), max(a, b)

def ann(s):
    s = (s or "").strip()
    if not s.startswith("ann="):
        return set()
    return {x for x in s[4:].split(";") if x}

def khop(c, d):
    if c["phan"] != d["phan"]:
        return False
    if d["phan"] == "dms":
        if c["doi_tuong"] != d["doi_tuong"]:
            return False
        kc, kd = khoang(c["vi_tri"]), khoang(d["vi_tri"])
        if kc is None:
            return d["loai"] in SU_KIEN_CAP_CLIP
        return kd is not None and kc[0] <= kd[1] + 3 and kd[0] <= kc[1] + 3
    if d["phan"] == "oms":
        return c["doi_tuong"] == d["doi_tuong"] and bool(ann(c["vi_tri"]) & ann(d["vi_tri"]))
    # hoso
    if d["doi_tuong"] == "ma_tran":
        return c["doi_tuong"] == "ma_tran" and c["vi_tri"].strip() == d["vi_tri"].strip()
    cot = (c.get("vi_tri") or "").replace("+", " ").split()
    return c["doi_tuong"] in set(d["doi_tuong"].split(";")) and (not cot or d["vi_tri"] in cot)

def main(rp, dp):
    co = list(csv.DictReader(open(rp, encoding="utf-8")))
    da = list(csv.DictReader(open(dp, encoding="utf-8")))
    loi = [d for d in da if d["la_loi"] == "1"]
    bay = [d for d in da if d["la_loi"] == "0"]
    bat = set(); dung = 0; nham_bay = defaultdict(list); nham_khac = []
    for c in co:
        m_loi = [d["ma"] for d in loi if khop(c, d)]
        m_bay = [d for d in bay if khop(c, d)]
        bat.update(m_loi)
        if m_loi:
            dung += 1
        elif m_bay:
            for d in m_bay: nham_bay[d["ma"]].append(c)
        else:
            nham_khac.append(c)
    print(f"Cờ: {len(co)}   cờ trúng lỗi thật: {dung}   precision ≈ {dung / max(1, len(co)):.0%}")
    print(f"Lỗi thật: {len(loi)}   bắt được: {len(bat)}   recall = {len(bat) / max(1, len(loi)):.0%}\n")
    theo = defaultdict(lambda: [0, 0])
    for d in loi:
        k = (d["phan"], d["loai"]); theo[k][1] += 1
        if d["ma"] in bat: theo[k][0] += 1
    print("Recall theo loại lỗi:")
    for (p, l), (a, b) in sorted(theo.items()):
        print(f"  {p:5s} {l:22s} {a}/{b}" + ("" if a == b else "   <- còn lọt"))
    print("\nLỗi bỏ lọt:")
    for d in loi:
        if d["ma"] not in bat:
            print(f"  {d['ma']} {d['phan']} {d['doi_tuong'][:40]} {d['vi_tri']}  {d['mo_ta']}")
    print("\nCa HỢP LỆ bị cờ nhầm (đọc lại guideline):")
    for ma, cs in nham_bay.items():
        d = next(x for x in bay if x["ma"] == ma)
        print(f"  {ma} {d['doi_tuong'][:30]} {d['vi_tri']}: {d['mo_ta']}  ({len(cs)} cờ, vd quy_tac={cs[0]['quy_tac']})")
    print(f"\nCờ không khớp đáp án nào: {len(nham_khac)}")
    dem = defaultdict(int)
    for c in nham_khac: dem[(c["phan"], c["quy_tac"])] += 1
    for (p, q), n in sorted(dem.items(), key=lambda x: -x[1])[:12]:
        print(f"  {p:5s} {q:24s} {n}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__); sys.exit(1)
    main(sys.argv[1], sys.argv[2])
