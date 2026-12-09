# Báo cáo cá nhân · Day 23

- MSSV: 2A202603211
- Họ và tên: Võ Duy Thành
- Tên nhóm: LabelKing

## Phần việc và bằng chứng

- **Setup.** Dựng `.venv` (Python 3.12), kiểm đủ gói trong `requirements.txt` và `opencv-python` để `xem.py` đọc được video. Chạy bản gốc trên lô luyện được 30 cờ, precision 26,7%, recall 30,8%, khớp số trong README.
  - Trên Windows, console cp1252 không in được tiếng Việt nên script lỗi ở dòng `print`. Tôi thêm `sys.stdout.reconfigure(encoding="utf-8")` vào `main()`. Lỗi này không ảnh hưởng nội dung report.
- **TODO-1, kiểm phiếu** (`todo1_hoso_phieu`). Chỉ xét clip `source=real`. Thứ tự kiểm: thiếu `consent_id` → mã không có trong bảng phiếu → phiếu của người khác → phiếu không hợp lệ (thiếu ô tick, `nguoi_tick` khác `nguoi_tham_gia`, `da_rut`). Mỗi clip dừng ở lỗi đầu tiên để không hỏi một clip hai lần.
  - Lô luyện: hết 21 cờ nhầm synthetic của bản gốc.
  - Lô chấm: 17 cờ (2 thiếu phiếu, 1 sai người, 14 phiếu không hợp lệ).
- **TODO-2, chia tập và ma trận** (`todo2_hoso_chia_tap_ma_tran`). Synthetic nằm ở test, rò rỉ người (báo theo `person_id`), ô ma trận đếm clip thật theo `phu_kien` × `light`. Lô chấm có mục tiêu 10/ô, khác lô luyện (5), nên tôi đọc từ `muc_tieu.json` chứ không ghi cứng.
- **(+) Danh tính nâng cao** (`tuychon_danh_tinh_nang_cao`). Hàm này thay hẳn checker cơ bản trong `main()`, vì checker cơ bản cờ cả "GPS tắt" (bẫy CAB-L01-032). Bắt được:
  - tên chữ thường `tran.thi.binh_dms03.mp4`;
  - toạ độ không có chữ GPS ở `cab_2078`;
  - biển số `30A-512.34` ở `cab_2276`.
- **CVAT.** Tạo task `day23-LabelKing-CAB-B01-OMS-QC` trên CVAT local: 40 ảnh, labels kèm thuộc tính seat/age/belt/part. Import `instances_default.json` (COCO 1.0) được 266 shape, nhiều hơn 264 annotation vì mặt nạ nhiều polygon bị tách. Khải dùng task này để soi lại mặt nạ.
- **Xác nhận cờ hồ sơ:** I-028 đến I-038, I-041 đến I-043 trong `ket-qua/issue_list.csv`.

## Điều rút ra

Cờ `thieu_phieu` của `cab_2033` ("phiếu gửi sau") và `cab_2275` ("đã đồng ý miệng") là lỗi thật. Nhưng khi đối chiếu `phieu_dong_y.csv` thì C035 và C039 đều đã có và còn hiệu lực, chỉ là manifest chưa nối. Vì vậy việc cần làm là đối chiếu rồi điền `consent_id`, không phải xoá clip.

Ngược lại `cab_2094` dùng C001 của P001 trong khi clip ghi P002. P002 cũng là người bị rò rỉ train/test (I-034). Tôi chưa biết lỗi nằm ở `person_id` hay `consent_id`, nên ghi việc cần làm là mở clip xác định người trước rồi mới sửa một trong hai cột. Nếu sửa vội `consent_id` mà người trong clip thật ra là P001 thì vết rò rỉ sẽ đổi chỗ chứ không hết.
