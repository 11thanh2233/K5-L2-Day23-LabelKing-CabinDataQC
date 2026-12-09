# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Trần Quang Nam (nhóm LabelKing)   Ngày: 09/12/2026   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

Report: [`ket-qua/report_CAB-B01.csv`](../../ket-qua/report_CAB-B01.csv), sinh bằng `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` ở commit nộp. Issue: [`ket-qua/issue_list.csv`](../../ket-qua/issue_list.csv) (43 dòng), ảnh cắt trong [`ket-qua/issue/`](../../ket-qua/issue/).

Trên lô luyện CAB-L01, script đạt precision 100%, recall 100% phần bắt buộc (26/26), phần điểm cộng 5/5 và không có cờ nhầm. Đáp án lô luyện chỉ dùng để chỉnh ngưỡng. Lô chấm không có đáp án nên các số bên dưới là số đếm của nhóm.

## 1. Máy quét gì

| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest, 56 phiếu, 110 người, 354 dòng chia tập, 15 ô ma trận | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2 880 frame, 11 sự kiện, 143 695 dòng điểm mặt | 19 | 15 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn (person, child_seat, item, seatbelt), 1 632 dòng điểm pose | 14 | 9 |
| **Tổng** | | **62** | **50** |

Quy tắc chạy: 4 checker có sẵn (bỏ checker thiếu phiếu cơ bản, thay checker danh tính cơ bản bằng bản nâng cao), TODO-1 đến TODO-7 và 4 nhóm tuỳ chọn (danh tính nâng cao, MAR/kịch bản, OMS nâng cao, vị trí Bài 3).

## 2. Người xem gì

- **Đã xác nhận cả 62/62 cờ**, ghi thành 43 dòng issue. Một dòng có thể gom nhiều cờ cùng gốc, ví dụ 5 clip của phiếu C021 đã rút.
  - OMS: mở ảnh bằng `src/xem.py oms` cho cả 14 cờ, gồm toàn bộ 9 cờ mức `cao`. Nhóm cũng nạp 40 ảnh và nhãn COCO vào task CVAT `day23-LabelKing-CAB-B01-OMS-QC` để soi lại box và mặt nạ.
  - DMS: mở frame bằng `xem.py dms` và biểu đồ EAR/MAR bằng `xem.py ear`. Với đoạn frame thì chọn một frame nằm trong đoạn.
  - Hồ sơ: đối chiếu từng khoá dòng trong `manifest.csv`, `phieu_dong_y.csv`, `chia_tap.csv`, `nguoi_tham_gia.csv`.
- **Kết quả: 62 lỗi thật, 0 hợp lệ, nên precision ước lượng là 100%.** Có 4 cặp cờ cùng gốc (ear_vs_nhan + su_kien_vs_frame ở cab_1004 92–109; su_kien_vs_frame + frame_thieu_su_kien ở cab_1001; hai cờ dao_trai_phai ở cab_1002; hai mắt ear_vs_nhan). Mỗi cặp chỉ là một việc sửa.
- **Ca cần phân biệt "lỗi ở đâu".** Cờ EAR cab_1003 154–171 ([I-022](../../ket-qua/issue/cab_1003_f160.png)) có mắt mở thật, chỉ EAR mắt trái ảnh thấp vì chấm lóa trên kính. Lỗi nằm ở điểm Bài 3, nhãn `eye=open` vẫn đúng, nên sửa điểm và giữ nhãn. Ngược lại cab_1004 92–109 ([I-021](../../ket-qua/issue/cab_1004_f100.png)) hai mắt nhắm thật, nên sửa nhãn.
- **Mẫu kiểm tay ngoài cờ: 6 ảnh OMS** (5, 7, 14, 25, 30, 39) **và phần không cờ của 2 clip DMS** (cab_1005, cab_1008: xem toàn clip trên biểu đồ EAR/MAR, ngoài các đoạn đã cờ). Không thấy lỗi mới trong phạm vi quy tắc. Có 2 ca hợp lệ được giữ nguyên: ghế trẻ em trống ảnh 39 (#257) và người lớn bế trẻ ở S3 ảnh 7. Mẫu nhỏ (6/26 ảnh không cờ, 2/8 clip) nên chỉ nói được là lỗi lọt **không nhiều**, chưa ước lượng được tỉ lệ.
- **Hai điểm ngoài quy tắc thấy khi mở ảnh:** ảnh 28 và ảnh 33 có vật che thân người nhưng không có box `item`. Đã ghi vào I-009 và I-012 để người phụ trách quyết định có cần gán item không.

## 3. Rủi ro đã biết (phần còn lọt)

- **Script không thấy:**
  - Box lỏng hoặc lệch, sai `age` giữa trẻ lớn và người lớn ở ghế sau. Chỉ bắt được trẻ ở ghế lái.
  - Vật hoặc người thiếu nhãn hẳn. Riêng trẻ trong ghế trẻ em có quy tắc pixel.
  - Điểm Bài 3 lệch ít (< 10% bề rộng mặt), mặt nạ dây vẽ thiếu một phần.
  - Pose đảo L/R chỉ ở tay hoặc chân. Script chỉ so vai và hông, đúng guideline vì khoanh tay là hợp lệ.
  - Nhãn `head`/`gaze` sai mà không có sự kiện đi kèm.
- **Quy tắc có thể báo nhầm ở lô khác:**
  - `ghe_tre_khong_tre` dựa vào độ tương phản lòng ghế (ảnh mô phỏng: trống ≈ 3, có trẻ ≈ 40). Trên ảnh camera thật, chăn hoặc đồ chơi trong ghế sẽ gây cờ nhầm. Phải coi là mức `thap` và luôn mở ảnh.
  - Ngưỡng MAR 0,5 và EAR 45% chọn theo dữ liệu mô phỏng. Người nói to hoặc mắt híp bẩm sinh có thể chạm ngưỡng.
  - `seat_theo_hong` cần pose hông. Người không có pose hoặc hông bị che sẽ không được kiểm.
- **Hồ sơ:** script tin cột `source`. Nếu một clip thật bị ghi nhầm `synth` thì sẽ lọt cả kiểm phiếu lẫn kiểm tập test.

## 4. Quyết định lô: Release / Hold / Rework

- **Quyết định: Hold.** Lô không được gửi khách hoặc team model ở trạng thái hiện tại. Nhãn DMS/OMS chỉ cần sửa theo issue (Rework phần nhãn), nhưng phần hồ sơ có lỗi pháp lý phải giữ lại trước.
- **Lý do (dẫn mã issue):**
  - Đồng ý: P021 đã rút đồng ý nhưng 5 clip vẫn trong lô ([I-029](../../ket-qua/issue_list.csv)). Có 9 clip dùng phiếu không hợp lệ ([I-030](../../ket-qua/issue_list.csv), [I-031](../../ket-qua/issue_list.csv)), 2 clip thật không có phiếu ([I-028](../../ket-qua/issue_list.csv), [I-041](../../ket-qua/issue_list.csv)) và 1 clip dùng phiếu của người khác ([I-032](../../ket-qua/issue_list.csv)).
  - Danh tính lộ: tên thật trong tên file, toạ độ, biển số (I-036, I-037, I-038, I-042, I-043).
  - Tập test bẩn: 3 ảnh synthetic nằm trong test (I-033). P002 có clip ở cả train và test (I-034), nên số đo model trên test sẽ cao giả.
  - Nhãn: 14 lỗi OMS (I-001 đến I-014, gồm 9 lỗi mức cao) và 19 cờ DMS (I-015 đến I-027, I-039, I-040). Không lỗi nào làm hỏng cả clip hay ảnh, đều sửa tại chỗ được.
- **Việc phải xong trước khi gửi khách:**
  1. Xoá 5 clip của P021 cùng nhãn, ghi log và báo team model (Thành).
  2. Tạm giữ clip của P026, P045 và cab_2033, cab_2275 cho tới khi có phiếu hợp lệ. Sửa consent/person của cab_2094 (Thành).
  3. Đổi tên file và xoá toạ độ, biển số trong `ghi_chu` (Thành).
  4. Chuyển syn_0001–0003 về train, gom clip của P002 về một tập (Thành, báo team model).
  5. Sửa nhãn OMS trong CVAT theo I-001 đến I-014 (Khải). Sửa nhãn DMS và điểm Bài 3 theo I-015 đến I-027, I-039, I-040 (Dũng, Hiếu).
  6. Chạy lại `kiem_cabin.py`. Chỉ Release khi report không còn cờ mức `cao` chưa xử lý.
  7. Ma trận phủ còn thiếu ô `khau_trang` × `nang_gat` (0/10), `dem_ir` (7/10), `ham` (8/10) (I-035). Báo team thu thập cho đợt sau. Việc này không chặn Release nếu khách chấp nhận phủ thiếu và có ghi rõ trong hồ sơ.
