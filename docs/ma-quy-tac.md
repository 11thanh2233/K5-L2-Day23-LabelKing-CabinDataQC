# Mã quy tắc trong report

Dùng mã dưới đây ở cột `quy_tac`. Đặt `phan` thành `hoso`, `dms` hoặc `oms`. Cờ có mã khác vẫn có thể đọc để kiểm tay, nhưng grader chỉ cộng điểm cho mã khớp loại lỗi.

- `hoso` dùng tên file, mã phiếu hoặc mã người làm `doi_tuong`, và tên cột làm `vi_tri`. Với ô ma trận, dùng `ma_tran` và `<phu_kien>|<light>`.
- `dms` dùng mã clip và frame hoặc khoảng `a-b` (tính cả hai đầu). Cờ cấp clip được phép để trống vị trí nếu quy tắc không có đoạn frame. Grader không ghép cờ cấp clip với đáp án có đoạn frame.
- `oms` dùng `image_id` và `ann=<id>`. Dùng dấu chấm phẩy khi có nhiều mã annotation. Grader cần ít nhất một ID trùng với đáp án.

| Phần | Kiểm tra | Mã quy tắc |
| --- | --- | --- |
| Hồ sơ cơ bản | Tên hoặc tọa độ | `danh_tinh` (mã starter), `danh_tinh_ten`, `danh_tinh_gps` |
| TODO-1 | Thiếu phiếu, mã không tồn tại, sai người, bị rút hoặc phiếu sai | `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le` |
| TODO-2 | Dữ liệu synthetic ở test, một người nhiều tập, ô phủ thiếu | `synth_trong_test`, `ro_ri_nguoi`, `o_thieu` |
| DMS cơ bản | Khoảng sự kiện đảo hoặc quá ngắn | `end_nho_hon_start`, `su_kien_qua_ngan` |
| TODO-3 | Sự kiện lệch nhãn, thiếu sự kiện, nhãn sai tập giá trị, sự kiện chồng | `su_kien_vs_frame`, `frame_thieu_su_kien`, `gia_tri_khong_hop_le`, `chong_lan` |
| TODO-4 | EAR lệch nhãn | `ear_vs_nhan` |
| TODO-5 | Trùng điểm, thiếu skeleton, Occluded + Outside, đảo trái/phải | `trung_point_id`, `thieu_skeleton`, `occ_va_out`, `dao_trai_phai` |
| OMS cơ bản | Trùng ghế, trẻ ở ghế lái, thiếu thuộc tính | `trung_ghe`, `tre_ghe_lai`, `thieu_thuoc_tinh` |
| TODO-6 | Thiếu mặt nạ dây chéo, phủ tay, mặt nạ trùng | `thieu_mat_na`, `mat_na_phu_tay`, `mat_na_trung` |
| TODO-7 | Thiếu pose, Occluded + Outside, thiếu scope, đảo trái/phải | `thieu_pose`, `pose_occ_out`, `pose_thieu_scope`, `pose_dao_lr` |
| Danh tính nâng cao | Mẫu tên, tọa độ bổ sung và biển số | `danh_tinh_ten_nang_cao`, `danh_tinh_gps_nang_cao`, `danh_tinh_bien_so` |
| MAR/kịch bản | MAR và số sự kiện | `mar_vs_nhan`, `lech_kich_ban` |
| OMS nâng cao | Dây thiếu căn cứ, ghế trẻ em, ghế theo hông | `belt_khong_can_cu`, `ghe_tre_lech`, `ghe_tre_khong_tre`, `seat_theo_hong` |
| Vị trí Bài 3 | Điểm ngoài hộp, nhảy điểm, thứ tự dọc | `diem_ngoai_hop`, `nhay_diem`, `thu_tu_doc` |

Một đoạn gần ranh giới được nới tối đa 3 frame khi so đáp án. Dùng mã quy tắc đúng với hiện tượng, kể cả khi cùng một clip hoặc annotation có nhiều lỗi.
