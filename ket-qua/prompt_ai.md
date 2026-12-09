# Quy tắc nhờ trợ lý viết code — `dao_trai_phai` (TODO-5, Bài 3)

Người làm: Nguyễn Minh Hiếu (2A202603169). Người kiểm chéo: Bùi Anh Dũng.

Mình chọn quy tắc đảo trái/phải vì đây là lỗi dễ sai nhất của Bài 3: người gán hay lấy trái/phải theo người trong ảnh, còn guideline lấy theo ảnh. Quy tắc nhỏ, đủ để thử hết các ca sai và ca đúng bằng tay.

## Prompt đã gửi (4 phần theo mẫu)

```text
1. Dữ liệu vào
   - dms/face_points.csv, cột: clip, frame, group, skeleton, point_id, x, y, occluded, outside.
   - Toạ độ pixel, gốc trên-trái; x tăng sang phải ẢNH. Điểm outside=1 có x, y để trống.
   - Script đã nạp sẵn L["diem"]: dict (clip, frame) -> list dòng (dict chuỗi) của face_points.csv.

2. Quy tắc (chép từ guideline Day 21 · Bài 3, không suy đoán thêm)
   - Facial Landmark 50, trái/phải TÍNH THEO ẢNH.
   - Skeleton lấy theo cột skeleton, KHÔNG suy từ point_id:
     longmaytrai 0–4, longmayphai 5–9, mattrai 14–21, matphai 22–29.
   - Với mỗi (clip, frame, group): trung bình x các điểm có toạ độ của mattrai phải NHỎ HƠN của matphai;
     trung bình x của longmaytrai phải NHỎ HƠN của longmayphai.
   - Bỏ qua cặp nào thiếu hẳn một bên (đó là lỗi thieu_skeleton, có quy tắc riêng).
   - Điểm occluded=1 vẫn có toạ độ ước lượng -> vẫn dùng. Điểm outside=1 không có toạ độ -> bỏ.
   - Gộp các frame liền nhau của cùng clip + cùng nội dung lỗi thành đoạn bằng gop_frame().

3. Kết quả ra
   - Gọi flag("dms", clip, "a-b", "dao_trai_phai", "cao", "Bài 3", chi_tiet) cho mỗi đoạn,
     dòng sẽ vào ket-qua/report_CAB-B01.csv với cột phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet.
   - chi_tiet ghi group và cặp skeleton bị đảo.

4. Ràng buộc
   - Chỉ thư viện chuẩn (statistics, collections). Dưới 15 dòng cho phần quy tắc. Không đọc ảnh/video.
   - Không sửa dữ liệu, chỉ báo cờ.
```

## Chỗ mình phải sửa trong code nhận về

1. Bản đầu lấy skeleton theo khoảng `point_id` (14–21, 22–29). Ở ca đảo, người gán đổi **tên skeleton** chứ không đổi số điểm, nên lọc theo số sẽ không bắt được. Sửa lại lọc theo cột `skeleton` như prompt đã ghi.
2. Bản đầu gọi `float(p["x"])` cho mọi điểm và lỗi `ValueError` ở điểm outside (x trống). Thêm điều kiện `p["x"] != ""`.
3. Bản đầu so sánh `<` nên frame có hai tâm bằng nhau bị bỏ qua. Đổi thành cờ khi `mean(trai) >= mean(phai)`, vì hai mắt trùng tâm cũng là nhãn sai.
4. Bản đầu báo mỗi frame một dòng (31 dòng cho đoạn 160–190 của lô luyện). Thêm gom theo `(clip, quy_tac, chi_tiet)` rồi `gop_frame()` để còn một dòng mỗi đoạn.

## Thử trước khi tin

Bộ thử lấy 10 frame đúng đầu tiên của `luyen/CAB-L01` clip `cab_9001` (frame 0–9), mỗi ca sửa một frame. Mỗi ca chạy riêng `todo5_bai3_cau_truc()` và đếm cờ `dao_trai_phai`. Script thử để ngoài repo, chỉ đọc dữ liệu lô luyện.

| Ca | Cách tạo | Kỳ vọng | Kết quả |
| --- | --- | --- | --- |
| S1 | Đổi tên skeleton `mattrai` ↔ `matphai` | ≥ 1 cờ | 1 cờ |
| S2 | Đổi tên `longmaytrai` ↔ `longmayphai` | ≥ 1 cờ | 1 cờ |
| S3 | Đảo cả mắt lẫn lông mày | ≥ 1 cờ | 2 cờ (mỗi cặp một dòng) |
| S4 | Đảo mắt, thêm 2 điểm `mattrai` outside (x trống) | ≥ 1 cờ | 1 cờ |
| S5 | Đảo lông mày và dịch cả mặt +200 px (đầu quay) | ≥ 1 cờ | 1 cờ |
| D1 | Frame gốc | 0 cờ | 0 cờ |
| D2 | Dịch cả mặt +150 px | 0 cờ | 0 cờ |
| D3 | `matphai` occluded=1 (vẫn có toạ độ) | 0 cờ | 0 cờ |
| D4 | Bỏ hẳn `longmayphai` | 0 cờ `dao_trai_phai` | 0 cờ (chỉ ra `thieu_skeleton`) |
| D5 | `matphai` dịch −25 px, hai mắt sát nhau nhưng đúng thứ tự | 0 cờ | 0 cờ |

Kết quả: 5/5 ca sai có cờ, 5/5 ca đúng không có cờ.

## Kết quả trên dữ liệu thật

- Lô luyện: cờ `cab_9002 160-190` cho cả mắt và lông mày, trùng đáp án CAB-L01-004.
- Lô chấm: cờ `cab_1002 30-60`. Mở frame 45 (`ket-qua/issue/cab_1002_f45.png`): nhóm `...trai` (xanh) nằm bên phải ảnh, xác nhận lỗi thật (I-015).

## Giới hạn

- So tâm trung bình nên không bắt ca chỉ đảo **một vài điểm** trong cùng skeleton (ví dụ khoé 14 và 18 đổi chỗ). Ca đó cần kiểm thứ tự điểm trong vòng mắt.
- Mặt quay gần 90° có thể làm hai mắt chồng nhau trên ảnh. Trong lô này `head` chỉ có front/down/up/right nhẹ nên chưa gặp, nhưng với lô khác nên bỏ qua frame `head` = left/right khi tâm hai mắt cách nhau dưới vài pixel.
