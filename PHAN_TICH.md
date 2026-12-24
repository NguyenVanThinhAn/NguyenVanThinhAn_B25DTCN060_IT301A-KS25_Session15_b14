# Phân tích và thiết kế: ghép chuyến đi chung

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `match_v1(requests)` | requests (list[tuple[str, str, str]]) gồm (mã khách, điểm đón, điểm đến) | Tuple (pairs, waiting): pairs là list cặp (khách chờ, khách mới) theo thứ tự ghép; waiting là list khách còn chờ theo thứ tự đặt | Chiều ngược (X -> Y và Y -> X): 2 tuyến khác nhau, không ghép; viết khác kiểu/khoảng trắng: chuẩn hóa bằng route_of nên vẫn ghép; tự ghép (cùng mã khách, cùng tuyến): bỏ qua yêu cầu sau; danh sách rỗng trả về ([], []) |
| `match_v2(requests)` | requests (list[tuple[str, str, str]]) | Cùng kết quả với match_v1(requests) | Cùng kết quả với match_v1(requests); 100.000 yêu cầu (50.000 tuyến x 2 khách) xử lý dưới 1 giây |
| `match_lines(requests)` | requests (list[tuple[str, str, str]]) | List các dòng Ghép <khách chờ> + <khách mới>, dòng cuối Còn chờ: <danh sách> | Danh sách rỗng hoặc không ai còn chờ: dòng cuối ghi Còn chờ: không có |

## 2. Giải pháp 1

Ý tưởng: Lưu các khách đang chờ trong một list các cặp (route, customer_id) theo thứ tự đặt. Khi có yêu cầu mới, chuẩn hóa tuyến bằng route_of rồi duyệt tuyến tính từ đầu đến cuối waiting để tìm phần tử có cùng route. Nếu tìm thấy và khác mã khách thì ghép cặp và xóa khỏi waiting; nếu trùng mã khách (tự ghép) thì bỏ qua; nếu không thấy thì thêm vào cuối waiting.

Minh họa trên ví dụ ở mục 1:
- KH01 đặt Mỹ Đình -> Nội Bài: waiting = [((MỸ ĐÌNH, NỘI BÀI), KH01)].
- KH03 đặt mỹ đình -> nội bài: chuẩn hóa thành (MỸ ĐÌNH, NỘI BÀI), duyệt waiting thấy KH01 nên ghép (KH01, KH03) và xóa KH01 khỏi waiting.
- KH04 đặt Nội Bài -> Mỹ Đình: (NỘI BÀI, MỸ ĐÌNH) khác chiều nên không khớp, thêm KH04 vào waiting.

Mã giả:
pairs = []
waiting = []
với mỗi (customer_id, pickup, dropoff) trong requests:
  route = route_of(pickup, dropoff)
  found_idx = -1
  với i từ 0 đến len(waiting) - 1:
    nếu waiting[i][0] == route:
      found_idx = i
      dừng
  nếu found_idx == -1:
    thêm (route, customer_id) vào waiting
  ngược lại:
    waiting_id = waiting[found_idx][1]
    nếu waiting_id != customer_id:
      xóa waiting[found_idx]
      thêm (waiting_id, customer_id) vào pairs
trả về (pairs, danh sách customer_id trong waiting)

## 3. Giải pháp 2

Ý tưởng: Dùng dict (bảng băm) làm waiting ánh xạ trực tiếp khóa route = (điểm đón, điểm đến) sang mã khách đang chờ. Mỗi yêu cầu tra cứu trực tiếp khóa route trong thời gian trung bình O(1): nếu có người khác đang chờ thì pop ra để ghép, nếu trùng mã khách thì bỏ qua, nếu chưa có thì lưu vào waiting. Nhờ Python 3.7+ giữ thứ tự chèn của dict, list(waiting.values()) cuối cùng luôn đúng thứ tự đặt.

Minh họa trên ví dụ ở mục 1:
- KH01 đặt Mỹ Đình -> Nội Bài: waiting = {(MỸ ĐÌNH, NỘI BÀI): KH01}.
- KH03 đặt mỹ đình -> nội bài: chuẩn hóa thành (MỸ ĐÌNH, NỘI BÀI), tra khóa thấy ngay KH01 nên pop và ghép (KH01, KH03).
- KH04 đặt Nội Bài -> Mỹ Đình: khóa (NỘI BÀI, MỸ ĐÌNH) chưa có nên thêm waiting[(NỘI BÀI, MỸ ĐÌNH)] = KH04.

Mã giả:
pairs = []
waiting = {}
với mỗi (customer_id, pickup, dropoff) trong requests:
  route = route_of(pickup, dropoff)
  nếu route có trong waiting:
    waiting_id = waiting[route]
    nếu waiting_id != customer_id:
      xóa waiting[route]
      thêm (waiting_id, customer_id) vào pairs
  ngược lại:
    waiting[route] = customer_id
trả về (pairs, list(waiting.values()))

## 4. Đo thời gian và số thao tác

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số thao tác GP1 | Số thao tác GP2 |
|---|---|---|---|---|
| n = 2.000 | 0.0638 | 0.0003 | 1.999.000 | 2.000 |
| n = 4.000 | 0.2679 | 0.0007 | 7.998.000 | 4.000 |
| n = 8.000 | 1.1155 | 0.0014 | 31.996.000 | 8.000 |

Phiên bản Python và máy đo: Python 3.15.3, macOS (Darwin arm64, 27.3.0).

## 5. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | O(n^2) trong trường hợp xấu nhất | O(n) trung bình (mỗi yêu cầu O(1)) |
| Bộ nhớ phụ (Big-O) | O(n) | O(n) |
| Kết quả đo | Tăng gấp ~4 lần khi n tăng đôi (0.0638s -> 0.2679s -> 1.1155s) | Tăng tuyến tính rất nhỏ (0.0003s -> 0.0007s -> 0.0014s) |
| Dễ đọc, dễ bảo trì | Dễ hiểu nhưng có vòng lặp lồng nhau và thao tác pop(found_idx) | Ngắn gọn, thể hiện rõ ánh xạ tuyến -> khách chờ |
| Phù hợp với bối cảnh | Không phù hợp: mới 8.000 tuyến đã mất hơn 1 giây, không chịu nổi 100.000 yêu cầu | Rất phù hợp, tìm người chờ gần như tức thì trong giờ cao điểm sân bay |

Giải pháp được chọn và lý do: Chọn Giải pháp 2 (match_v2 dùng dict) cho match_lines vì đạt thời gian trung bình O(n), chạy n = 8.000 tuyến khác nhau chỉ mất 0.0014 giây (nhanh hơn khoảng 800 lần so với Giải pháp 1), số thao tác tăng tuyến tính đúng bằng n, mã ngắn gọn dễ bảo trì và xử lý 100.000 yêu cầu xa dưới ngưỡng 1 giây của đề.

## 6. Chạy tay

| Yêu cầu | Giải pháp 1 (hàng chờ) | Giải pháp 2 (hàng chờ) | Cặp đã ghép |
|---|---|---|---|
| 1. KH01 (MĐ-NB) | [(MĐ-NB, KH01)] (0 so sánh) | {MĐ-NB: KH01} (1 tra cứu) | [] |
| 2. KH02 (HK-NB) | [(MĐ-NB, KH01), (HK-NB, KH02)] (1 so sánh) | {MĐ-NB: KH01, HK-NB: KH02} (1 tra cứu) | [] |
| 3. KH03 (MĐ-NB) | [(HK-NB, KH02)] (1 so sánh) | {HK-NB: KH02} (1 tra cứu) | [(KH01, KH03)] |
| 4. KH04 (NB-MĐ) | [(HK-NB, KH02), (NB-MĐ, KH04)] (1 so sánh) | {HK-NB: KH02, NB-MĐ: KH04} (1 tra cứu) | [(KH01, KH03)] |
| 5. KH05 (HK-NB) | [(NB-MĐ, KH04)] (1 so sánh) | {NB-MĐ: KH04} (1 tra cứu) | [(KH01, KH03), (KH02, KH05)] |
| 6. KH06 (MĐ-NB) | [(NB-MĐ, KH04), (MĐ-NB, KH06)] (1 so sánh) | {NB-MĐ: KH04, MĐ-NB: KH06} (1 tra cứu) | [(KH01, KH03), (KH02, KH05)] |
| 7. KH06 (MĐ-NB) | [(NB-MĐ, KH04), (MĐ-NB, KH06)] (2 so sánh, tự ghép nên bỏ qua) | {NB-MĐ: KH04, MĐ-NB: KH06} (1 tra cứu, tự ghép nên bỏ qua) | [(KH01, KH03), (KH02, KH05)] |
| 8. KH07 (CG-HĐ) | [(NB-MĐ, KH04), (MĐ-NB, KH06), (CG-HĐ, KH07)] (2 so sánh) | {NB-MĐ: KH04, MĐ-NB: KH06, CG-HĐ: KH07} (1 tra cứu) | [(KH01, KH03), (KH02, KH05)] |

Số phép so sánh: giải pháp 1 là 9 phép so sánh tuyến (0 + 1 + 1 + 1 + 1 + 1 + 2 + 2), giải pháp 2 là 8 phép tra cứu khóa trong dict (mỗi yêu cầu 1 lần).
