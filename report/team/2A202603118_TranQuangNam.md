# Báo cáo cá nhân · Day 23

- MSSV: 2A202603118
- Họ và tên: Trần Quang Nam
- Tên nhóm: LabelKing

## Phần việc và bằng chứng

- **Phân vai** trong `TEAM.md`. Mỗi bạn nhận một phần script, rồi tự xác nhận cờ của phần mình. Người kiểm chéo là người không viết quy tắc đó.
- **Chạy report lô chấm** `ket-qua/report_CAB-B01.csv` ở bản script cuối: 62 cờ (hồ sơ 29, DMS 19, OMS 14; 50 mức cao).
  - Trước khi commit, tôi chạy lại lần hai ra file khác và so `cmp`: trùng từng byte. Report trong fork vì thế khớp với report Coach tái tạo.
- **Theo dõi chỉ số lô luyện** sau mỗi lượt ghép code:

  | Mốc | Cờ | P bắt buộc | R bắt buộc | Điểm cộng P / R |
  | --- | ---: | ---: | ---: | --- |
  | Bản gốc | 30 | 26,7% | 30,8% | 0 / 0 |
  | + TODO-1/2 | 25 | 94,1% | 61,5% | – |
  | + TODO-3/4 | 31 | 95,0% | 73,1% | – |
  | + TODO-5 | 35 | 95,7% | 84,6% | – |
  | + TODO-6/7 | 39 | 96,3% | 100% | – |
  | + tuỳ chọn (bản cuối) | 43 | 100% | 100% | 100% / 100% (5/5) |

- **Soát `issue_list.csv`.** 43 dòng phủ cả 62 cờ, đủ 9 cờ OMS mức cao. Mỗi dòng có vị trí đúng định dạng report, ảnh cắt hoặc bảng và cột, điều khoản guideline, người xử lý và việc cần làm.
- **Viết Ô 4** `report/team/group_report.md` và chốt quyết định lô.

## Điều rút ra

Ca tôi cân nhắc lâu nhất là chọn **Hold** hay **Rework**. Nếu chỉ nhìn nhãn thì lô cần Rework: 14 lỗi OMS và 19 cờ DMS đều sửa tại chỗ được, không ảnh hay clip nào hỏng hẳn.

Nhưng hồ sơ có lỗi mà sửa nhãn không giải quyết được:
- P021 đã rút đồng ý từ 01/12 mà 5 clip vẫn trong lô;
- phiếu C045 do nhân viên tick thay người tham gia;
- có tên thật, toạ độ và biển số trong manifest.

Gửi những dữ liệu này đi là sai cam kết với người tham gia, dù nhãn có đúng. Vì vậy tôi chọn Hold: lô chưa rời nhóm cho tới khi xoá clip của P021, giữ riêng clip phiếu lỗi và xoá thông tin định danh. Song song đó vẫn Rework nhãn theo issue.

Điều kiện Release tôi ghi trong Ô 4 là chạy lại script và không còn cờ mức `cao` chưa xử lý. Riêng ô ma trận thiếu là việc của đợt thu sau, không chặn lô này.

Một điều nữa: precision ước lượng 100% trên lô chấm là do nhóm tự xác nhận, trên mẫu nhóm tự chọn. Nó không nói gì về phần lọt. Mẫu ngoài cờ của nhóm còn nhỏ (6 ảnh, phần không cờ của 2 clip), nên Ô 4 chỉ dám ghi "chưa thấy lỗi mới", không đưa ra tỉ lệ lọt.
