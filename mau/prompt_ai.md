# Nhờ trợ lý AI viết một quy tắc kiểm — mẫu 4 phần (Day 23 · chặng 4)

1. **Dữ liệu vào**: tên tệp, tên cột, đơn vị (ví dụ: `dms/frames.csv` cột clip, frame, eye…; `dms/face_points.csv`
   cột clip, frame, point_id, x, y, occluded, outside; 30 fps; start/end tính cả hai đầu).
2. **Quy tắc** — chép từ guideline, không để AI đoán (ví dụ: mattrai 14–21, khoé 14 và 18, cặp đứng 15–21, 17–19;
   cờ đoạn ≥ 5 frame eye=open mà EAR < 45% trung vị EAR lúc mở của chính clip).
3. **Kết quả ra**: thêm dòng vào `ket-qua/report_CAB-B01.csv` với cột phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet.
4. **Ràng buộc**: chỉ thư viện chuẩn (math, statistics, csv); dưới 15 dòng mỗi quy tắc; không đọc ảnh/video.

**Không dán ảnh mặt hay video vào trợ lý AI.** Chỉ dán tên cột và vài dòng toạ độ đã giả danh hoá.

## Thử trước khi tin (nộp kèm)
- 5 dòng/đoạn SAI cố ý  -> script phải ra đủ 5 cờ.
- 5 dòng/đoạn ĐÚNG     -> script phải ra 0 cờ.
- Ghi lại: prompt, số cờ ở mỗi bộ thử, chỗ bạn phải sửa code AI viết.
