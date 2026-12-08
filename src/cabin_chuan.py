"""cabin_chuan.py — quy ước nhãn cabin của khoá (Day 21, Day 22) dùng chung cho Day 23.

Mọi hằng số ở đây lấy từ guideline lớp học:
  - DMS: 4 nhóm nhãn từng frame + 3 sự kiện (Day 21), 30 fps, start/end tính cả hai đầu.
  - Bài 3: Facial Landmark 50, trái/phải TÍNH THEO ẢNH.
  - OMS: 3 lớp box, ghế S1–S5, thuộc tính seat/age/belt/can_review (Day 22).
  - Bài 2: mặt nạ dây an toàn, part = diagonal (dây chéo vai) | lap (dây ngang hông).
  - Bài 4: Human Pose 17 điểm đánh số 1–17, L = bên trái ảnh = số lẻ, R = bên phải ảnh = số chẵn.
"""
import csv, json, math

FPS = 30

# ---------- DMS: nhãn từng frame (Day 21) ----------
GIA_TRI = {
    "eye":   ["open", "half", "closed", "occluded"],
    "mouth": ["closed", "talk", "yawn", "occluded"],
    "head":  ["front", "left", "right", "down", "up"],
    "gaze":  ["road", "mirror", "cluster", "side", "phone"],
}
SU_KIEN = ["yawn", "eyes_closed", "phone"]
# Ngưỡng sự kiện (Day 21): nhắm mắt > 0,5 s  -> ít nhất 16 frame; ngáp, điện thoại >= 1 s -> ít nhất 30 frame
SO_FRAME_TOI_THIEU = {"eyes_closed": 16, "yawn": 30, "phone": 30}

# ---------- Bài 3: Facial Landmark 50 (trái/phải theo ảnh) ----------
SKELETON = {
    "longmaytrai": list(range(0, 5)),    # hướng vào
    "longmayphai": list(range(5, 10)),   # hướng ra
    "songmui":     list(range(10, 14)),  # hướng xuống
    "mattrai":     list(range(14, 22)),  # vòng kín, bắt đầu khoé bên trái ảnh, qua mí trên, về theo mí dưới
    "matphai":     list(range(22, 30)),
    "moingoai":    list(range(30, 42)),  # vòng kín, bắt đầu bên trái, chiều kim đồng hồ
    "moitrong":    list(range(42, 50)),
}
SKELETON_CUA_DIEM = {p: s for s, ps in SKELETON.items() for p in ps}
# Ngưỡng số điểm Visible tối thiểu của từng skeleton khi bị che (Day 21)
NGUONG_VISIBLE = {"longmaytrai": 3, "longmayphai": 3, "songmui": 2, "mattrai": 4,
                  "matphai": 4, "moingoai": 6, "moitrong": 4}
# EAR trên mắt 8 điểm: dùng 6 điểm (2 khoé + 2 cặp đứng). Phải hiệu chỉnh ngưỡng lại.
EAR_DIEM = {"mattrai": {"khoe": (14, 18), "cap": [(15, 21), (17, 19)]},
            "matphai": {"khoe": (22, 26), "cap": [(23, 29), (25, 27)]}}
# MAR trên môi trong: khoé 42, 46; giữa 44 (trên), 48 (dưới)
MAR_DIEM = {"khoe": (42, 46), "giua": (44, 48)}

# ---------- OMS (Day 22) ----------
GHE = ["S1", "S2", "S3", "S4", "S5"]          # S1 = ghế lái, S2 = ghế phụ
LOP_BOX = ["person", "child_seat", "item"]
THUOC_TINH_PERSON = {"seat": GHE, "age": ["adult", "child"],
                     "belt": ["fastened", "not_fastened", "unknown"]}
SEAT_ITEM = GHE + ["floor", "other"]
PHAN_DAY = ["diagonal", "lap"]                 # Bài 2: dây chéo vai, dây ngang hông

# ---------- Bài 4: pose 17 điểm, đánh số 1–17 ----------
TEN_DIEM_POSE = {1: "mui", 2: "mat_R", 3: "mat_L", 4: "tai_R", 5: "tai_L", 6: "vai_R", 7: "vai_L",
                 8: "khuyu_R", 9: "khuyu_L", 10: "co_tay_R", 11: "co_tay_L", 12: "hang_R",
                 13: "hang_L", 14: "goi_R", 15: "goi_L", 16: "co_chan_R", 17: "co_chan_L"}
# Cặp (R chẵn, L lẻ). L nằm bên trái ảnh nên x(L) < x(R) — với vai và háng gần như luôn đúng.
CAP_POSE = [(2, 3), (4, 5), (6, 7), (8, 9), (10, 11), (12, 13), (14, 15), (16, 17)]
MOC_DAU = [1, 2, 3, 4, 5]
NGUONG_POSE_VISIBLE = 6

# ---------- tiện ích ----------
def doc_csv(duong_dan):
    with open(duong_dan, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def kc(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])

def ear_mat(diem, mat):
    """diem: dict point_id -> (x, y). Trả None nếu thiếu điểm."""
    cfg = EAR_DIEM[mat]
    can = [cfg["khoe"][0], cfg["khoe"][1]] + [p for c in cfg["cap"] for p in c]
    if any(p not in diem for p in can):
        return None
    ngang = kc(diem[cfg["khoe"][0]], diem[cfg["khoe"][1]])
    dung = sum(kc(diem[a], diem[b]) for a, b in cfg["cap"])
    return dung / (2 * ngang) if ngang > 0 else None

def mar(diem):
    a, b = MAR_DIEM["khoe"]; c, d = MAR_DIEM["giua"]
    if any(p not in diem for p in (a, b, c, d)):
        return None
    ngang = kc(diem[a], diem[b])
    return kc(diem[c], diem[d]) / ngang if ngang > 0 else None

def runs(day_bool):
    """Các đoạn liên tiếp True -> list (start, end) tính cả hai đầu."""
    out, s = [], None
    for i, v in enumerate(day_bool):
        if v and s is None:
            s = i
        if not v and s is not None:
            out.append((s, i - 1)); s = None
    if s is not None:
        out.append((s, len(day_bool) - 1))
    return out

def doc_coco(duong_dan):
    with open(duong_dan, encoding="utf-8") as f:
        d = json.load(f)
    ten_lop = {c["id"]: c["name"] for c in d["categories"]}
    return d, ten_lop
