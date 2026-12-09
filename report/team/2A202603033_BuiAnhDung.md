# Báo cáo cá nhân · Day 23

- MSSV: 2A202603033
- Họ và tên: Bùi Anh Dũng
- Tên nhóm: LabelKing

## Phần việc và bằng chứng

Mình làm phần DMS sự kiện và EAR/MAR trong `src/kiem_cabin.py`. Số liệu ở đây lấy từ lô luyện trước, sau đó chạy lô chấm.

| Bước | Cờ lô luyện | Precision bắt buộc | Recall bắt buộc |
| --- | ---: | ---: | ---: |
| Sau TODO-1/2 (Thành) | 25 | 94,1% | 61,5% |
| + TODO-3/4 bản đầu | 32 | 90,5% | 73,1% |
| + bỏ sự kiện đã có cờ ngắn/chồng, bỏ lệch mép 1–2 frame | 31 | 95,0% | 73,1% |

- **TODO-3** (`todo3_dms_su_kien_vs_frame`): giá trị ngoài tập, sự kiện chồng nhau, nhãn frame trong sự kiện, đoạn nhãn dài không có sự kiện.
  - Bản đầu cờ nhầm `cab_9004 53-53`: sự kiện chớp mắt 48–53 vốn đã bị cờ quá ngắn, frame 53 lại là `open`.
  - Mình sửa hai chỗ: bỏ qua sự kiện đã có cờ `su_kien_qua_ngan`/`chong_lan`, và bỏ đoạn `open` dưới 3 frame ở mép sự kiện, vì grader cũng nới 3 frame ở ranh giới.
- **TODO-4** (`todo4_dms_ear`): mức mở = trung vị EAR lúc `eye=open` của chính clip, mỗi mắt riêng, cờ đoạn ≥ 5 frame dưới 45%.
  - Clip đeo kính cab_9002 có mức mở chỉ ~0,21. Với ngưỡng chung 0,2 thì gần nửa clip bị cờ. Ngưỡng theo clip thì không cờ.
- **(+) MAR/kịch bản** (`tuychon_dms_mar_kich_ban`). Mình chọn ngưỡng MAR 0,5 sau khi in phân bố theo nhãn: ngáp ~0,6–1,1, nói ≤ 0,3, ngậm ~0,05.
  - Bản đầu của `lech_kich_ban` đếm thẳng số dòng sự kiện nên cờ trùng gốc với lỗi đã có (cab_9001, 9002, 9004 trên lô luyện).
  - Bản sau đếm sau khi bỏ sự kiện quá ngắn hoặc lệch nhãn, gộp sự kiện chồng nhau và cộng đoạn nhãn thiếu sự kiện. Lô luyện còn 0 cờ nhầm.
- **Xác nhận cờ DMS:** I-021 đến I-027, I-039, I-040. Ảnh trong `ket-qua/issue/` (`cab_1004_f100.png`, `cab_1003_f160.png`, `cab_1008_f150.png`, biểu đồ `*_ear.png`).

## Điều rút ra

Cờ `mar_vs_nhan` ở cab_1008 124–175 đáng chú ý nhất. Biểu đồ cho MAR ~1,0 suốt 52 frame. Frame 150 thấy miệng há rộng, mắt híp (`eye=half`), đúng dáng ngáp. Nhưng nhãn `mouth` xen kẽ `closed`/`talk` và không có sự kiện yawn.

Kịch bản DMS-08 chỉ ghi "nhìn điện thoại 2 lần", nên nếu chỉ kiểm theo kịch bản thì clip này "đúng". Người lái vẫn ngáp ngoài kịch bản, và nhãn phải theo hành vi thật trong video chứ không theo kịch bản. Mình ghi I-026 là lỗi thật: sửa `mouth=yawn`, thêm sự kiện yawn và báo người phụ trách, vì kịch bản và video lệch nhau.

Ngược lại cab_1005 có hai đoạn `talk` dài (MAR tới 0,29). Ngưỡng 0,5 bỏ qua chúng, đúng ý "nói chuyện không phải ngáp".
