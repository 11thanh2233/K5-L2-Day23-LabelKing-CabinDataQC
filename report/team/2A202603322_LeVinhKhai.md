# Báo cáo cá nhân · Day 23

- MSSV: 2A202603322
- Họ và tên: Lê Vĩnh Khải
- Tên nhóm: LabelKing

## Phần việc và bằng chứng

- **TODO-6, mặt nạ dây** (`todo6_bai2_mat_na`). Polygon được vẽ ra mảng bool bằng `PIL.ImageDraw` rồi so pixel bằng numpy.
  - `thieu_mat_na`: person `belt=fastened` mà ghế đó không có mặt nạ `diagonal`.
  - `mat_na_phu_tay`: cổ tay 10/11 Visible rơi vào pixel của mặt nạ chéo cùng ghế.
  - `mat_na_trung`: giao > 30% mặt nạ nhỏ hơn.
  - Bản đầu cờ nhầm 2 ca trên lô luyện: ảnh 3 #19 (người ngồi S5 bị gán S4, mặt nạ của họ ghi S5) và ảnh 13 #73 (ngực bị che). Đây là lỗi seat và lỗi belt, không phải thiếu mặt nạ. Tôi thêm hai điều kiện loại trừ: có mặt nạ chéo nằm trong box (khác seat), hoặc hai vai đều Occluded. Hai ca này để quy tắc OMS nâng cao hỏi đúng mã.
- **TODO-7, pose** (`todo7_bai4_pose`): `thieu_pose`, `pose_occ_out`, `pose_thieu_scope` (dưới 6 điểm Visible, còn mốc đầu, chưa ghi UNCERTAIN_SCOPE) và `pose_dao_lr` chỉ so vai 6/7 và hông 12/13. Không kiểm cổ tay vì khoanh tay hợp lệ.
  - Sau TODO-6/7, lô luyện đạt 26/26 phần bắt buộc.
- **(+) OMS nâng cao** (`tuychon_oms_nang_cao`):
  - `seat_theo_hong` chỉ hỏi khi seat khớp vùng của **đầu** (điểm 1) mà trung điểm hông ở ghế khác. Bản đầu không có điều kiện này nên cờ cả người bị gán sai ghế thông thường, vốn đã có cờ `trung_ghe`.
  - `belt_khong_can_cu`: `belt=fastened` mà hai vai đều Occluded.
  - `ghe_tre_lech`: box trẻ nằm trong `child_seat` khác seat.
  - `ghe_tre_khong_tre`: tôi đo độ lệch chuẩn sáng ở giữa nửa trên box ghế trẻ em. Trên 14 ghế trẻ em của hai lô, ghế trống ra 2–3, ghế có trẻ ra 37–43. Ngưỡng đặt 20. Ghế trống hợp lệ (ảnh 16 lô luyện, ảnh 10, 18, 37, 39 lô chấm) không còn bị hỏi.
- **Xác nhận toàn bộ 14 cờ OMS** (9 cờ mức cao). Tôi mở bằng `xem.py oms` và soi lại trong task CVAT Thành dựng. Cả 14 đều là lỗi thật: I-001 đến I-014, ảnh cắt `ket-qua/issue/oms_*.png`.

## Điều rút ra

Cờ `mat_na_phu_tay` ảnh 21 (#146, #145) là ca phải nhìn ảnh mới quyết được. Script chỉ biết điểm cổ tay 10 nằm trong polygon. Guideline có ca hợp lệ "tay trên dây": nếu mặt nạ đã cắt đúng phần tay thì cổ tay nằm ngoài vùng tô và script không cờ.

Mở ảnh thì thấy bàn tay phải đặt lên dây, polygon #146 tô qua cả bàn tay, nên đây là lỗi thật. Việc sửa là cắt vùng tay khỏi mặt nạ, không phải xoá mặt nạ hay đổi `belt`.

Với lô camera thật, điểm cổ tay có thể lệch vài pixel so với bàn tay. Tôi sẽ thêm bán kính đệm khoảng 10 px và giữ mức `cao`, nhưng bắt buộc mở ảnh trước khi sửa.
