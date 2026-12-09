"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics, sys
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {"thu_muc": lo}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    o_tick = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue                                   # synthetic: không có người thật, không cần phiếu
        f, cid = r["file"], r["consent_id"]
        if not cid:
            flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2", f"{r['person_id']}: clip thật không có consent_id")
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2", f"{cid} không có trong phieu_dong_y.csv")
            continue
        if p["person_id"] != r["person_id"]:
            flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2", f"{cid} của {p['person_id']}, clip của {r['person_id']}")
            continue
        ly_do = [f"thiếu tick {k}" for k in o_tick if p[k] != "1"]
        if p["nguoi_tick"] != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={p['nguoi_tick']}")
        if p["trang_thai"] == "da_rut":
            ly_do.append(f"đã rút {p['ngay_rut']}")
        if ly_do:
            flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2", f"{cid}: " + "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    nguon = {r["file"]: r["source"] for r in L["manifest"]}
    nguoi = {r["file"]: r["person_id"] for r in L["manifest"]}
    tap_cua_nguoi = defaultdict(lambda: defaultdict(list))
    for f, tap in L["chia_tap"].items():
        if tap == "test" and nguon.get(f) != "real":
            flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3", f"source={nguon.get(f)} nằm ở test")
        if nguon.get(f) == "real" and f in nguoi:
            tap_cua_nguoi[nguoi[f]][tap].append(f)
    for pid, taps in tap_cua_nguoi.items():
        if "train" in taps and "test" in taps:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"train: {len(taps['train'])} clip; test: {', '.join(taps['test'])}")
    mt = L["muc_tieu"]
    dem = Counter((L["nguoi"].get(r["person_id"], {}).get("phu_kien"), r["light"])
                  for r in L["manifest"] if r["source"] == "real")
    for pk in mt["hang"]:
        for light in mt["cot"]:
            n = dem[(pk, light)]
            if n < mt["muc_tieu_moi_o"]:
                flag("hoso", "ma_tran", f"{pk}|{light}", "o_thieu", "tb", "Ô 1",
                     f"{n} clip thật < mục tiêu {mt['muc_tieu_moi_o']}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    # sự kiện -> (cột nhãn frame, giá trị tương ứng)
    NHAN = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
    for clip, frs in L["frames"].items():
        # c) nhãn ngoài tập giá trị (kể cả ô trống)
        for cot, hop_le in GIA_TRI.items():
            sai = [int(r["frame"]) for r in frs if r[cot] not in hop_le]
            for a, b in gop_frame(sai):
                gt = sorted({frs[i][cot] for i in range(a, b + 1)})
                flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "tb", "DMS", f"{cot}={gt} ngoài {hop_le}")
        evs = [(e["row"], e["event"], *sorted((int(e["start"]), int(e["end"]))))
               for e in L["events"].get(clip, [])]
        # d) hai sự kiện cùng loại chồng nhau
        chong = set()
        for i, (r1, t1, s1, e1) in enumerate(evs):
            for r2, t2, s2, e2 in evs[i + 1:]:
                if t1 == t2 and s1 <= e2 and s2 <= e1:
                    chong |= {r1, r2}
                    flag("dms", clip, f"{min(s1, s2)}-{max(e1, e2)}", "chong_lan", "cao", "DMS",
                         f"{t1} dòng {r1} ({s1}-{e1}) chồng dòng {r2} ({s2}-{e2})")
        # a) bên trong sự kiện, nhãn frame phải khớp
        for row, ten, s, e in evs:
            cot, gt = NHAN[ten]
            doan = [r for r in frs if s <= int(r["frame"]) <= e]
            if not doan or e - s + 1 < SO_FRAME_TOI_THIEU[ten] or row in chong:
                continue                               # đã có cờ su_kien_qua_ngan / chong_lan cho dòng này
            if ten == "eyes_closed":
                mo = [int(r["frame"]) for r in doan if r["eye"] == "open"]
                for a, b in gop_frame(mo):
                    if b - a + 1 < 3:
                        continue                       # lệch 1–2 frame ở mép sự kiện: dung sai ranh giới
                    flag("dms", clip, f"{a}-{b}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {row} eyes_closed {s}-{e} nhưng eye=open {b-a+1} frame")
            else:
                khop = sum(r[cot] == gt for r in doan)
                if khop * 2 < len(doan):
                    flag("dms", clip, f"{s}-{e}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {row} {ten}: chỉ {khop}/{len(doan)} frame {cot}={gt}")
        # b) đoạn nhãn frame đủ dài nhưng không có sự kiện cùng loại phủ >= 1/2
        for ten, (cot, gt) in NHAN.items():
            for a, b in runs([r[cot] == gt for r in frs]):
                if b - a + 1 < SO_FRAME_TOI_THIEU[ten]:
                    continue
                phu = max((min(b, e) - max(a, s) + 1 for _, t, s, e in evs if t == ten), default=0)
                if phu * 2 < b - a + 1:
                    flag("dms", clip, f"{a}-{b}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{cot}={gt} liên tục {b-a+1} frame, không có sự kiện {ten}")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, frs in L["frames"].items():
        ear = {}                                       # frame -> {mắt: EAR}
        for r in frs:
            fr = int(r["frame"]); d = diem_dung_duoc(L, clip, fr)
            ear[fr] = {m: ear_mat(d, m) for m in EAR_DIEM}
        for m in EAR_DIEM:
            mo = [ear[int(r["frame"])][m] for r in frs if r["eye"] == "open" and ear[int(r["frame"])][m] is not None]
            if len(mo) < 10:
                continue
            muc_mo = statistics.median(mo)
            thap = [r["eye"] == "open" and ear[int(r["frame"])][m] is not None
                    and ear[int(r["frame"])][m] < 0.45 * muc_mo for r in frs]
            for a, b in runs(thap):
                if b - a + 1 >= 5:
                    tb = statistics.mean(ear[int(frs[i]["frame"])][m] for i in range(a, b + 1))
                    flag("dms", clip, f"{int(frs[a]['frame'])}-{int(frs[b]['frame'])}", "ear_vs_nhan", "cao", "DMS×Bài 3",
                         f"{m}: eye=open nhưng EAR TB {tb:.3f} < 45% mức mở {muc_mo:.3f} của clip")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    loi = defaultdict(list)                            # (clip, quy_tac, chi_tiet) -> [frame]
    for (clip, fr), ds in L["diem"].items():
        for grp in sorted({p["group"] for p in ds}):
            g = [p for p in ds if p["group"] == grp]
            dem = Counter(int(p["point_id"]) for p in g)
            for pid in sorted(k for k, n in dem.items() if n > 1):
                loi[(clip, "trung_point_id", f"{grp}: point {pid} lặp")].append(fr)
            co_sk = {p["skeleton"] for p in g}
            for sk in SKELETON:
                if sk not in co_sk:
                    loi[(clip, "thieu_skeleton", f"{grp}: thiếu {sk}")].append(fr)
            for p in g:
                if p["occluded"] == "1" and p["outside"] == "1":
                    loi[(clip, "occ_va_out", f"{grp}: điểm {p['point_id']} Occluded + Outside")].append(fr)
            x = defaultdict(list)
            for p in g:
                if p["x"] != "":
                    x[p["skeleton"]].append(float(p["x"]))
            for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
                if x[trai] and x[phai] and statistics.mean(x[trai]) >= statistics.mean(x[phai]):
                    loi[(clip, "dao_trai_phai", f"{grp}: {trai} nằm bên phải {phai} trên ảnh")].append(fr)
    for (clip, qt, ct), frs in sorted(loi.items()):
        for a, b in gop_frame(frs):
            flag("dms", clip, f"{a}-{b}", qt, "cao", "Bài 3", f"{ct} ({b-a+1} frame)")

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    import numpy as np
    from PIL import Image, ImageDraw
    ten = L["ten_lop"]
    kich_thuoc = {i["id"]: (i["width"], i["height"]) for i in L["coco"]["images"]}

    def mat_na(a, size):
        im = Image.new("1", size, 0); d = ImageDraw.Draw(im)
        for poly in a["segmentation"]:
            d.polygon([(poly[i], poly[i + 1]) for i in range(0, len(poly), 2)], fill=1)
        return np.array(im, dtype=bool)

    for img, anns in L["anh"].items():
        size = kich_thuoc[img]
        day = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
        mn = {a["id"]: mat_na(a, size) for a in day}
        cheo = defaultdict(list)                        # seat -> mặt nạ diagonal
        for a in day:
            if a.get("attributes", {}).get("part") == "diagonal":
                cheo[a["attributes"].get("seat")].append(a)
        def trong_box(a, p):                            # tâm mặt nạ nằm trong box person
            x, y, w, h = a["bbox"]; px, py, pw, ph = p["bbox"]
            return px <= x + w / 2 <= px + pw and py <= y + h / 2 <= py + ph
        for p in nguoi:
            at = p.get("attributes", {})
            pts = L["pose"].get(p["id"], {})
            vai_khuat = all(k in pts and pts[k]["occluded"] == "1" for k in (6, 7))
            # Có mặt nạ chéo trong box nhưng khác seat -> lỗi seat (seat_theo_hong);
            # hai vai bị che -> belt thiếu căn cứ (belt_khong_can_cu). Không hỏi thiếu mặt nạ.
            if at.get("belt") == "fastened" and not cheo.get(at.get("seat")) and not vai_khuat                     and not any(trong_box(a, p) for ds in cheo.values() for a in ds):
                flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"{at.get('seat')} belt=fastened nhưng không có mặt nạ diagonal")
            for a in cheo.get(at.get("seat"), []):
                for so in (10, 11):                     # cổ tay R, L
                    r = L["pose"].get(p["id"], {}).get(so)
                    if not r or r["x"] == "" or r["occluded"] != "0" or r["outside"] != "0":
                        continue
                    x, y = int(float(r["x"])), int(float(r["y"]))
                    if 0 <= y < size[1] and 0 <= x < size[0] and mn[a["id"]][y, x]:
                        flag("oms", img, f"ann={a['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                             f"cổ tay {so} Visible nằm trong mặt nạ diagonal {at.get('seat')}")
                        break
        for i, a in enumerate(day):
            for b in day[i + 1:]:
                giao = int((mn[a["id"]] & mn[b["id"]]).sum())
                nho = min(int(mn[a["id"]].sum()), int(mn[b["id"]].sum()))
                if nho and giao > 0.3 * nho:
                    flag("oms", img, f"ann={a['id']};{b['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"giao {giao} px = {giao / nho:.0%} mặt nạ nhỏ hơn")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    thay = lambda r: r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0"
    for img, anns in L["anh"].items():
        for p in anns:
            if ten[p["category_id"]] != "person":
                continue
            vt = f"ann={p['id']}"
            pts = L["pose"].get(p["id"])
            if not pts:
                flag("oms", img, vt, "thieu_pose", "cao", "Bài 4", "person không có skeleton")
                continue
            hai = [k for k, r in sorted(pts.items()) if r["occluded"] == "1" and r["outside"] == "1"]
            if hai:
                flag("oms", img, vt, "pose_occ_out", "cao", "Bài 4", f"điểm {hai} Occluded + Outside")
            n_thay = sum(thay(r) for r in pts.values())
            scope = {r["scope"] for r in pts.values()} - {""}
            if n_thay < NGUONG_POSE_VISIBLE and any(k in pts and thay(pts[k]) for k in MOC_DAU) \
                    and "UNCERTAIN_SCOPE" not in scope:
                flag("oms", img, vt, "pose_thieu_scope", "tb", "Bài 4",
                     f"{n_thay}/17 điểm Visible, scope={sorted(scope) or 'trống'}")
            for r_, l_ in ((6, 7), (12, 13)):
                if r_ in pts and l_ in pts and pts[r_]["x"] != "" and pts[l_]["x"] != "" \
                        and float(pts[l_]["x"]) >= float(pts[r_]["x"]):
                    flag("oms", img, vt, "pose_dao_lr", "cao", "Bài 4",
                         f"x({l_})={pts[l_]['x']} >= x({r_})={pts[r_]['x']}: L phải ở bên trái ảnh")
                    break

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí.
    Hàm này thay hẳn hoso_danh_tinh_co_ban trong main() để chữ 'GPS' đơn lẻ không còn bị cờ."""
    ten_hoa = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
    ho = "nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly|dinh|truong|lam|mai"
    ten_thuong = re.compile(rf"(?<![a-z])({ho})[._][a-z]+[._][a-z]+", re.I)
    toa_do = re.compile(r"-?\d{1,3}\.\d{3,}\s*,\s*-?\d{1,3}\.\d{3,}")
    bien_so = re.compile(r"\b\d{2}[A-Z]{1,2}\d?-\d{3}\.?\d{2}\b")
    for r in L["manifest"]:
        f, gc = r["file"], r["ghi_chu"]
        for cot, txt in (("file", f), ("ghi_chu", gc)):
            if ten_hoa.search(txt):
                flag("hoso", f, cot, "danh_tinh_ten", "cao", "Ô 2", f"tên dạng Ho_Ten trong {cot}")
            elif ten_thuong.search(txt):
                flag("hoso", f, cot, "danh_tinh_ten_nang_cao", "cao", "Ô 2", f"tên chữ thường '{ten_thuong.search(txt)[0]}' trong {cot}")
        if toa_do.search(gc):
            ma = "danh_tinh_gps" if re.search(r"gps", gc, re.I) else "danh_tinh_gps_nang_cao"
            flag("hoso", f, "ghi_chu", ma, "cao", "Ô 2", f"toạ độ {toa_do.search(gc)[0]}")
        if bien_so.search(gc):
            flag("hoso", f, "ghi_chu", "danh_tinh_bien_so", "cao", "Ô 2", f"biển số {bien_so.search(gc)[0]}")

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    # Ngưỡng MAR 0,5 chọn theo dữ liệu: ngáp thật ~0,6–1,1; nói chuyện <= 0,3; ngậm miệng ~0,05.
    for clip, frs in L["frames"].items():
        m = [mar(diem_dung_duoc(L, clip, int(r["frame"]))) for r in frs]
        cao = [v is not None and v >= 0.5 and r["mouth"] != "yawn" for r, v in zip(frs, m)]
        for a, b in runs(cao):
            if b - a + 1 >= 10:
                nhan = Counter(frs[i]["mouth"] for i in range(a, b + 1))
                flag("dms", clip, f"{a}-{b}", "mar_vs_nhan", "tb", "DMS×Bài 3",
                     f"MAR >= 0,5 trong {b-a+1} frame nhưng mouth={dict(nhan)}")
    kich_ban = {r["file"].rsplit(".", 1)[0]: r["scenario"] for r in L["manifest"]}
    for clip in L["frames"]:
        kb = L["kich_ban"].get(kich_ban.get(clip, ""))
        if not kb:
            continue
        ky_vong = Counter({k: int(v) for k, v in (x.split("=") for x in kb["su_kien_ky_vong"].split(";") if "=" in x)})
        # Đếm sau khi đã tính các lỗi có cờ riêng: bỏ sự kiện quá ngắn/lệch nhãn, gộp sự kiện chồng nhau,
        # cộng đoạn nhãn frame thiếu sự kiện. Chỉ hỏi khi số lần vẫn lệch kịch bản.
        frs = L["frames"][clip]
        cot = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
        da_gan = Counter()
        for ten, (c, gt) in cot.items():
            doan = [tuple(sorted((int(e["start"]), int(e["end"])))) for e in L["events"].get(clip, [])
                    if e["event"] == ten]
            doan = [(a, b) for a, b in doan if b - a + 1 >= SO_FRAME_TOI_THIEU[ten]
                    and 2 * sum(r[c] == gt for r in frs[a:b + 1]) >= b - a + 1]   # bỏ sự kiện lệch nhãn
            doan += [d for d in runs([r[c] == gt for r in frs]) if d[1] - d[0] + 1 >= SO_FRAME_TOI_THIEU[ten]]
            cuoi = -1
            for a, b in sorted(doan):
                if a > cuoi:
                    da_gan[ten] += 1
                cuoi = max(cuoi, b)
        if ky_vong != da_gan:
            flag("dms", clip, "", "lech_kich_ban", "thap", "DMS",
                 f"{kb['scenario']} kỳ vọng {dict(ky_vong) or '-'}, sự kiện + nhãn frame cho {dict(da_gan) or '-'}")

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    ten, vung = L["ten_lop"], L["vung_ghe"]
    trong = lambda x, y, b: b[0] <= x <= b[2] and b[1] <= y <= b[3]
    for img, anns in L["anh"].items():
        nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
        for p in nguoi:
            at, pts = p.get("attributes", {}), L["pose"].get(p["id"], {})
            vt = f"ann={p['id']}"
            hong = [pts[k] for k in (12, 13) if k in pts and pts[k]["x"] != ""]
            if len(hong) == 2:
                x = sum(float(r["x"]) for r in hong) / 2; y = sum(float(r["y"]) for r in hong) / 2
                ghe = [s for s, b in vung.items() if trong(x, y, b)]
                mui = pts.get(1)
                dau = [s for s, b in vung.items() if mui and mui["x"] != "" and trong(float(mui["x"]), float(mui["y"]), b)]
                # chỉ hỏi khi seat khớp vùng của ĐẦU mà hông ở ghế khác (gán seat theo đầu)
                if ghe and at.get("seat") not in ghe and at.get("seat") in dau:
                    flag("oms", img, vt, "seat_theo_hong", "tb", "Bài 1×Bài 4",
                         f"seat={at.get('seat')} nhưng trung điểm hông ({x:.0f},{y:.0f}) ở {ghe[0]}")
            if at.get("belt") == "fastened" and all(k in pts and pts[k]["occluded"] == "1" for k in (6, 7)):
                flag("oms", img, vt, "belt_khong_can_cu", "tb", "Bài 1",
                     "belt=fastened nhưng hai vai (6, 7) đều Occluded: không thấy dây thì là unknown")
        anh = None
        for g in (a for a in anns if ten[a["category_id"]] == "child_seat"):
            gx, gy, gw, gh = g["bbox"]; s = g.get("attributes", {}).get("seat")
            tre = [p for p in nguoi if p.get("attributes", {}).get("age") == "child"]
            lech = False
            for p in tre:
                x, y, w, h = p["bbox"]
                if trong(x + w / 2, y + h / 2, (gx, gy, gx + gw, gy + gh)) and p["attributes"].get("seat") != s:
                    lech = True
                    flag("oms", img, f"ann={g['id']};{p['id']}", "ghe_tre_lech", "tb", "Bài 1",
                         f"trẻ seat={p['attributes'].get('seat')} nằm trong child_seat {s}")
            if lech or any(p.get("attributes", {}).get("seat") == s for p in tre):
                continue
            # Ghế trẻ em trống trên ảnh mô phỏng là lòng ghế phẳng (độ lệch chuẩn ~3); có trẻ thì có
            # đầu/thân nên vùng giữa nửa trên box có độ tương phản cao. Ghế trống hợp lệ -> không hỏi.
            if anh is None:
                import numpy as np
                from PIL import Image
                ten_file = next(i["file_name"] for i in L["coco"]["images"] if i["id"] == img)
                anh = np.asarray(Image.open(os.path.join(L["thu_muc"], "oms", "anh", ten_file)).convert("L"), dtype=float)
            vung_giua = anh[int(gy + gh * .15):int(gy + gh * .45), int(gx + gw * .3):int(gx + gw * .7)]
            if vung_giua.size and vung_giua.std() > 20:
                flag("oms", img, f"ann={g['id']}", "ghe_tre_khong_tre", "thap", "Bài 1",
                     f"child_seat {s} có hình trong lòng ghế (std {vung_giua.std():.0f}) nhưng không có person child: thiếu nhãn trẻ? mở ảnh")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    for clip, frs in L["frames"].items():
        ngoai, nhay, doc = defaultdict(list), defaultdict(list), []
        tam_f, rong_f, sk_ngoai = {}, {}, set()          # frame -> {skeleton: tâm}; (frame, skeleton) có điểm ngoài hộp
        for r in frs:
            fr = int(r["frame"])
            x1, y1, x2, y2 = (float(r[k]) for k in ("face_x1", "face_y1", "face_x2", "face_y2"))
            rong_f[fr] = x2 - x1
            pts = [p for p in L["diem"][(clip, fr)] if p["x"] != "" and p["outside"] == "0"]
            tam = defaultdict(list)
            for p in pts:
                x, y = float(p["x"]), float(p["y"])
                tam[p["skeleton"]].append((x, y))
                if not (x1 <= x <= x2 and y1 <= y <= y2):
                    ngoai[p["point_id"]].append(fr); sk_ngoai.add((fr, p["skeleton"]))
            tam_f[fr] = {k: (statistics.mean(a for a, _ in v), statistics.mean(b for _, b in v)) for k, v in tam.items()}
            t = tam_f[fr]
            if r["head"] != "up" and all(k in t for k in ("mattrai", "matphai", "songmui", "moingoai")):
                if not (t["mattrai"][1] + t["matphai"][1]) / 2 < t["songmui"][1] < t["moingoai"][1]:
                    doc.append(fr)                      # head=up (ngửa mặt, camera táp-lô) là hợp lệ: bỏ qua
        # Nhảy điểm = gai một frame: tâm skeleton lệch > 10% bề rộng mặt so với CẢ frame trước và sau,
        # trong khi frame trước và sau gần nhau. Đoạn đảo trái/phải kéo dài không phải gai, đã có cờ riêng.
        for fr in tam_f:
            a, b, c = tam_f.get(fr - 1), tam_f[fr], tam_f.get(fr + 1)
            if not a or not c:
                continue
            nguong = 0.1 * rong_f[fr]
            for sk in b:
                if sk in a and sk in c and (fr, sk) not in sk_ngoai and math.dist(b[sk], a[sk]) > nguong                         and math.dist(b[sk], c[sk]) > nguong and math.dist(a[sk], c[sk]) <= nguong:
                    nhay[sk].append(fr)
        for pid, ds in ngoai.items():
            for a, b in gop_frame(ds):
                flag("dms", clip, f"{a}-{b}", "diem_ngoai_hop", "tb", "Bài 3", f"điểm {pid} nằm ngoài hộp mặt")
        for sk, ds in nhay.items():
            for a, b in gop_frame(ds):
                flag("dms", clip, f"{a}-{b}", "nhay_diem", "tb", "Bài 3", f"{sk}: gai 1 frame, lệch > 10% bề rộng mặt so với frame trước và sau")
        for a, b in gop_frame(doc):
            flag("dms", clip, f"{a}-{b}", "thu_tu_doc", "thap", "Bài 3", "thứ tự dọc mắt < mũi < miệng bị đảo, head khác up")

# =====================================================================
def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")   # Windows console cp1252 không in được tiếng Việt
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
