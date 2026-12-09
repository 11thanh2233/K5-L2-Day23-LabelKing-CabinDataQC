# Báo cáo cá nhân · Day 23

- MSSV: 2A202603169
- Họ và tên: Nguyễn Minh Hiếu
- Tên nhóm: LabelKing

## Phần việc và bằng chứng

Mình phụ trách Bài 3 (Facial Landmark 50) trong script và viết `ket-qua/prompt_ai.md`.

1. **TODO-5** (`todo5_bai3_cau_truc`): kiểm theo từng `(clip, frame, group)`.
   - `trung_point_id`: một Point ID xuất hiện hơn 1 lần.
   - `thieu_skeleton`: trong 7 skeleton, cái nào không có dòng nào.
   - `occ_va_out`: điểm vừa occluded=1 vừa outside=1.
   - `dao_trai_phai`: tâm x của mattrai ≥ matphai, longmaytrai ≥ longmayphai.

   Lỗi gom theo `(clip, quy_tac, chi_tiet)` rồi `gop_frame()`, nên đoạn 31 frame thành 1 dòng. Sau TODO-5, recall bắt buộc lô luyện lên 84,6% (22/26).
   Ca bẫy `khau_trang_outside` (môi outside, không occluded) không bị cờ, vì chỉ cờ khi cả hai cờ trạng thái cùng bật.
2. **(+) Vị trí Bài 3** (`tuychon_bai3_vi_tri`).
   - `diem_ngoai_hop`: điểm có toạ độ nằm ngoài hộp mặt của `frames.csv`.
   - `nhay_diem`: bản đầu so mỗi frame với frame trước, ra 9 cờ nhầm trên lô luyện. Đoạn đảo trái/phải 160–190 nhảy ở hai mép, và một điểm sống mũi lọt ngoài hộp kéo theo tâm `songmui`. Mình đổi định nghĩa thành **gai một frame**: lệch > 10% bề rộng mặt so với cả frame trước lẫn frame sau, trong khi hai frame kề nhau gần nhau, và bỏ skeleton có điểm ngoài hộp. Lô luyện còn 0 cờ nhầm, vẫn bắt CAB-L01-002.
   - `thu_tu_doc`: bỏ qua frame `head=up`, vì ngửa mặt với camera táp-lô là hợp lệ. Lô chấm có 72 frame `up` ở cab_1006 và không cờ frame nào.
3. **Xác nhận cờ Bài 3:** I-015 đến I-020. Ảnh: `cab_1002_f45.png`, `cab_1005_f205.png`, `cab_1006_f50.png`, `cab_1006_f225.png`, `cab_1001_f180.png`, `cab_1007_f90.png`.
4. **Prompt viết quy tắc `dao_trai_phai`:** 5 ca sai đều có cờ, 5 ca đúng đều 0 cờ. Chi tiết và các chỗ phải sửa nằm trong `ket-qua/prompt_ai.md`.

## Điều rút ra

Cờ `thieu_skeleton` ở cab_1006 20–80 (thiếu `longmayphai`) mình định giải thích là "bị che nên không gán". Mở frame 50 thì thấy vật sáng che ở **bên trái ảnh**, còn lông mày bên phải ảnh vẫn rõ. Vậy đây là lỗi thật chứ không phải ca bị che.

Kể cả khi bị che, guideline Day 21 cũng không cho bỏ cả skeleton. Phải gán điểm với `occluded=1`, và chỉ coi là thiếu khi số điểm Visible dưới ngưỡng (`longmayphai` cần 3). Nếu không mở ảnh, rất dễ gắn nhầm "trái/phải" theo người trong ảnh và kết luận ngược.
