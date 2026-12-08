# Rubric · Day 23

| Tiêu chí | Điểm | Bằng chứng |
| --- | ---: | --- |
| Script bắt buộc | 40 | Coach chạy script trong `src/` trên CAB-B01 chuẩn. Grader tính precision, recall và thống kê theo loại từ report tái tạo |
| Issue list | 25 | Ít nhất 20 cờ đã xác nhận, đủ cờ OMS mức cao trên report tái tạo. Có đúng vị trí, bằng chứng, điều khoản guideline, người xử lý và việc cần làm. Quyết định phân biệt lỗi thật và hợp lệ |
| Ô 4 và quyết định lô | 20 | Số liệu khớp report tái tạo, mô tả cách chọn mẫu, ghi phần có thể bỏ lọt và dẫn issue cho quyết định |
| Quy tắc nhờ AI | 10 | Prompt đủ bốn phần, quy tắc bám guideline, có kết quả thử 5 sai và 5 đúng |
| Ô 5 tự chấm | 5 | Mỗi thành viên nộp riêng Ô 5 qua LMS, có bằng chứng và việc cụ thể trước Day 24 |
| Quy tắc nâng cao | +10 | Tối đa 2,5 điểm mỗi nhóm gồm danh tính nâng cao, MAR/kịch bản, OMS nâng cao và vị trí Bài 3 |

## 40 điểm script

| Chỉ số bắt buộc | Ngưỡng và điểm |
| --- | --- |
| Recall | ≥85% được 25 điểm. Từ 70% đến dưới 85% được 18. Từ 50% đến dưới 70% được 10 |
| Precision | ≥75% được 15 điểm. Từ 60% đến dưới 75% được 10. Từ 40% đến dưới 60% được 5 |

Dưới ngưỡng thấp nhất được 0 cho chỉ số đó. Dùng chỉ số trước khi làm tròn. Mục tiêu lô luyện là recall ≥80%, precision ≥70% trên phần bắt buộc.

Grader khớp mã quy tắc, đối tượng và vị trí. Một lỗi và một cờ chỉ được ghép một lần. Cờ khác cùng trỏ tới một lỗi đã được ghép được liệt kê là cờ trùng và không tăng tử số hay mẫu số precision. Các quy tắc và lỗi nâng cao được báo riêng.

## Điểm cộng

Coach kiểm từng nhóm quy tắc chọn làm. Tối đa 1,5 điểm cho quy tắc đúng có bằng chứng tìm được lỗi hoặc kết quả thử trên dữ liệu mẫu. Tối đa 1 điểm cho mẫu hợp lệ đối chứng và giải thích giới hạn. Điểm cộng được ghi riêng, ngoài 100 điểm chính.
