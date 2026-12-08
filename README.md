# Day 23 · GĐ2 — Thực hành: kiểm chéo lô cabin CAB-B01 theo Bài 1–4

AI20K · L2–L3 · Section 6 Trong cabin. Buổi 4 giờ: lý thuyết + demo, rồi 60 phút thực hành trong lớp.
Phần còn lại là **Lab Assignment**, nộp trên LMS trước buổi Day 24.

## Bối cảnh

Sáng thứ Năm, lô cabin mới về. Ba ô đầu của hồ sơ gói dữ liệu cabin (kịch bản, đồng ý, synthetic) đã có,
nhưng chưa ai kiểm lô. Việc của bạn hôm nay: **máy quét toàn bộ, người mở ảnh xem phần máy gắn cờ,
rồi điền ô 4 của hồ sơ và quyết định lô** (Release / Hold / Rework, như Day 7).

Lô này là bản thu nhỏ để học: dữ liệu và ảnh đều là **mô phỏng** (hình vẽ sơ đồ, không có người thật),
nhưng định dạng và quy ước nhãn giống hệt Day 21–22.

## Trong thư mục

```
cabin_chuan.py      quy ước nhãn của khoá (đọc trước!) + hàm EAR, MAR, runs
kiem_cabin.py       script QC của bạn: 4 phần có sẵn + TODO-1…7 + phần tuỳ chọn
cham_report.py      đối chiếu report với đáp án lô luyện
xem.py              mở ảnh/frame có vẽ nhãn để xác nhận cờ
mau/                mẫu: issue_list.csv, ho_so_o4.md, prompt_ai.md, tu_cham.csv
luyen/CAB-L01/      lô luyện (4 clip DMS, 16 ảnh OMS, 141 dòng manifest) + luyen/dap_an_CAB-L01.csv
lo/CAB-B01/         lô chấm (8 clip DMS, 40 ảnh OMS, 354 dòng manifest), không có đáp án
```

Mỗi lô gồm:

| Thư mục | Tệp | Nội dung |
|---|---|---|
| `hoso/` | `manifest.csv` | file, person_id, scenario, camera, light, source, consent_id (+ cột ghi_chu của bản nháp) |
| | `nguoi_tham_gia.csv` | person_id, nhóm tuổi, phụ kiện (kinh / khau_trang / khong), nguồn |
| | `phieu_dong_y.csv` | 6 ô tick, ai tick, trạng thái (hieu_luc / da_rut) |
| | `chia_tap.csv`, `kich_ban.csv`, `muc_tieu.json` | chia tập của team model; kịch bản + số sự kiện kỳ vọng; mục tiêu mỗi ô ma trận |
| `dms/` | `frames.csv` | mỗi frame: hộp mặt + eye, mouth, head, gaze, can_review (Day 21) |
| | `events.csv` | row, clip, event (yawn / eyes_closed / phone), start, end — 30 fps |
| | `face_points.csv` | Bài 3: 50 điểm mỗi frame, có occluded / outside, **trái/phải theo ảnh** |
| | `video/*.mp4` | "ảnh" để người kiểm mở xem, góc trên có số frame |
| `oms/` | `instances_default.json` | COCO 1.0 xuất từ CVAT: person, child_seat, item (Bài 1) + seatbelt (Bài 2) |
| | `pose_points.csv` | Bài 4: 17 điểm đánh số 1–17, L = trái ảnh = số lẻ; cột scope |
| | `so_do_ghe.json`, `anh/*.jpg` | vùng ghế S1–S5 trên ảnh camera trần; ảnh để xác nhận |

Những điểm khác với lab Day 22, đọc trước khi viết quy tắc OMS:

- **Camera khác, sơ đồ ghế khác.** Lab Day 22 dùng camera nhìn hàng ghế sau: không thấy S1, S2, và S3 nằm bên trái ảnh. Lô hôm nay dùng camera trần thấy cả 5 ghế; camera nhìn về phía sau nên **S1 (ghế lái) và S3 nằm bên phải ảnh**. Luôn lấy vùng ghế từ `so_do_ghe.json` của lô, không nhớ theo Day 22.
- **Cùng thuộc tính, khác định dạng tệp.** Lab Day 22 xuất "CVAT for images 1.1" (XML, hai task OMS và Pose). Lô hôm nay để nhãn OMS ở COCO 1.0 (như Day 5 GĐ1) và pose ở `pose_points.csv`, nối với box bằng `person_ann_id`. Lớp, seat, age, belt, can_review giữ nguyên nghĩa.
- **`can_review` của trẻ.** Đúng guideline Day 22, mọi box `age=child` đều bật `can_review=true`. Đó là hàng chờ người phụ trách xem, **không phải lỗi**, nên đừng cờ nó.
- Bài 4 (pose): vai 6/7 và hông 12/13 lấy số theo vị trí trên ảnh; khuỷu, cổ tay, gối, cổ chân đi theo vai/hông cùng tay, cùng chân, kể cả khi khoanh tay.
- Bài 2 (mặt nạ dây) học trong video Day 22; lab Day 22 chỉ thực hành box và pose. Hôm nay bạn chỉ **kiểm** mặt nạ bằng script, không vẽ.

## Cài đặt

Python 3.10+, `pip install numpy pillow matplotlib` (thêm `opencv-python` hoặc có `ffmpeg` để `xem.py` đọc frame video).
Chạy được trên Colab: tải zip lên, `!unzip`, rồi chạy như dưới.

```bash
python kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv
python cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv     # bản gốc: recall ~26%, precision ~27%
python xem.py ear luyen/CAB-L01 cab_9002                       # EAR/MAR theo thời gian + nhãn + sự kiện
python xem.py dms luyen/CAB-L01 cab_9002 85                    # frame 85 + 50 điểm + nhãn frame
python xem.py oms luyen/CAB-L01 9                              # ảnh 9 + box, mặt nạ dây, pose
```

## Trong lớp — 60 phút

| Phút | Việc |
|---|---|
| 0–10 | Giảng viên demo: chạy bản gốc trên lô luyện, đọc `cham_report`, mở 2 cờ bằng `xem.py` |
| 10–40 | Làm **TODO-3** (sự kiện ↔ nhãn frame) và **TODO-4** (EAR theo từng clip) trên lô luyện; chạy lại `cham_report` |
| 40–55 | Chạy trên `lo/CAB-B01`, mở 5 cờ DMS, ghi 5 dòng `issue_list.csv` đủ 4 trường |
| 55–60 | Mỗi nhóm đọc precision / recall lô luyện, một ca "cờ đúng nhưng sửa khác chỗ" |

## Lab Assignment — nộp trên LMS trước Day 24

1. **Script** — hoàn thành TODO-1…7 trong `kiem_cabin.py`. Mục tiêu trên lô luyện: recall ≥ 80%, precision ≥ 70%.
2. **Chạy lô chấm** — `python kiem_cabin.py lo/CAB-B01 --out report_CAB-B01.csv`.
3. **Mở ảnh xác nhận** ít nhất 20 cờ (mọi cờ mức `cao` của OMS + mẫu các phần còn lại). Ghi `issue_list.csv` theo mẫu.
   Mỗi issue đủ **4 thứ**: mã ảnh/frame · ảnh cắt hoặc toạ độ · Bài + phiên bản guideline + điều khoản · người xử lý + việc cần làm.
   Ghi rõ `quyet_dinh`: `loi_that` hay `hop_le`. Cờ đúng chưa chắc sửa nhãn: có khi phải sửa điểm Bài 3, có khi giữ nguyên.
4. **Ô 4 hồ sơ** — điền `mau/ho_so_o4.md`: máy quét gì, người xem gì, precision ước lượng, rủi ro đã biết, quyết định lô.
5. **Một quy tắc nhờ AI viết** — theo `mau/prompt_ai.md`: nộp prompt + bộ thử 5 sai / 5 đúng + kết quả.
6. **Ô 5 — tự chấm** — `mau/tu_cham.csv`, nộp riêng cho giảng viên (không vào gói gửi khách).

Nộp một tệp zip: `kiem_cabin.py`, `report_CAB-B01.csv`, `issue_list.csv` + thư mục `issue/` (ảnh cắt), `ho_so_o4.md`, `prompt_ai.md`, `tu_cham.csv`.

### Thang điểm (100 + 10)

| Phần | Điểm | Chấm thế nào |
|---|---|---|
| Script TODO-1…7 | 40 | Giảng viên chạy trên lô chấm với đáp án ẩn: recall theo từng loại lỗi bắt buộc, precision chung |
| Danh sách issue | 25 | Đủ 4 trường; quyết định đúng ở ca hợp lệ dễ cờ nhầm; việc cần làm đúng chỗ (nhãn hay điểm hay phiếu) |
| Ô 4 + quyết định lô | 20 | Số liệu khớp report; nói thật phần còn lọt; quyết định có dẫn issue |
| Quy tắc nhờ AI | 10 | Prompt đủ 4 phần, quy tắc chép từ guideline, bộ thử 5 sai / 5 đúng chạy đúng |
| Tự chấm | 5 | Chấm thật lòng, có một việc cụ thể làm được trước Day 24 |
| Tuỳ chọn (+) | +10 | Danh tính nâng cao, MAR + kịch bản, OMS nâng cao, Bài 3 vị trí |

## Năm điều dễ sai

1. **Trái/phải tính theo ảnh** — cả Bài 3 (mattrai 14–21 nằm bên trái ảnh) lẫn Bài 4 (L = số lẻ = bên trái ảnh).
2. **Synthetic không cần phiếu đồng ý** — cờ "thiếu phiếu" cho ảnh synthetic là cờ nhầm.
3. **Ngưỡng EAR theo từng người** — người đeo kính có EAR lúc mở thấp hơn; một ngưỡng chung sẽ cờ nhầm cả clip.
4. **Hai box cùng ghế chưa chắc sai** — trẻ trong ghế trẻ em (child_seat + person cùng seat) và người lớn bế trẻ là hợp lệ.
5. **Báo cáo là câu hỏi** — mở ảnh rồi mới quyết; đừng xoá hay sửa hàng loạt theo cờ.
