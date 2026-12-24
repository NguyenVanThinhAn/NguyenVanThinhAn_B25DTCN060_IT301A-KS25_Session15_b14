"""Ghép chuyến đi chung (cùng điểm đón, cùng điểm đến) cho dịch vụ đi chung của Xanh SM."""


def route_of(pickup, dropoff):
    """Có sẵn. Tuyến chuẩn hóa: tuple (điểm đón, điểm đến), bỏ khoảng trắng hai đầu, chữ in hoa."""
    return (pickup.strip().upper(), dropoff.strip().upper())


def match_v1(requests):
    """Giải pháp 1: (list cặp đã ghép theo thứ tự ghép, list khách còn chờ theo thứ tự đặt)."""
    # Ý tưởng: lưu khách chờ trong list các cặp (route, customer_id); với mỗi yêu cầu mới, duyệt tuyến tính tìm người cùng tuyến để ghép hoặc bỏ qua nếu tự ghép.
    # Độ phức tạp: thời gian O(n^2) (trường hợp xấu nhất), bộ nhớ phụ O(n).
    pairs = []
    waiting = []
    for customer_id, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)
        found_idx = -1
        for i in range(len(waiting)):
            if waiting[i][0] == route:
                found_idx = i
                break

        if found_idx == -1:
            waiting.append((route, customer_id))
        else:
            waiting_id = waiting[found_idx][1]
            if waiting_id != customer_id:
                waiting.pop(found_idx)
                pairs.append((waiting_id, customer_id))

    waiting_ids = [customer_id for _, customer_id in waiting]
    return (pairs, waiting_ids)


def match_v2(requests):
    """Giải pháp 2: cùng kết quả với giải pháp 1."""
    # Ý tưởng: dùng dict (bảng băm) ánh xạ tuyến chuẩn hóa sang mã khách đang chờ; tra cứu, thêm và xóa đều O(1), giữ nguyên thứ tự đặt nhờ thứ tự chèn của dict.
    # Độ phức tạp: thời gian trung bình O(n), bộ nhớ phụ O(n).
    pairs = []
    waiting = {}
    for customer_id, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)
        if route in waiting:
            waiting_id = waiting[route]
            if waiting_id != customer_id:
                pairs.append((waiting.pop(route), customer_id))
        else:
            waiting[route] = customer_id

    return (pairs, list(waiting.values()))


def match_lines(requests):
    """Các dòng kết quả cho màn hình điều phối."""
    # Ý tưởng: gọi match_v2 (O(n)) để ghép chuyến nhanh với dữ liệu lớn rồi định dạng từng dòng thông báo ghép và dòng còn chờ.
    # Độ phức tạp: thời gian trung bình O(n), bộ nhớ phụ O(n).
    pairs, waiting = match_v2(requests)
    lines = [f"Ghép {first} + {second}" for first, second in pairs]
    if waiting:
        lines.append(f"Còn chờ: {', '.join(waiting)}")
    else:
        lines.append("Còn chờ: không có")
    return lines


if __name__ == "__main__":
    requests = [("KH01", "Mỹ Đình", "Nội Bài"), ("KH02", "Hoàn Kiếm", "Nội Bài"), ("KH03", "mỹ đình ", "nội bài"),
                ("KH04", "Nội Bài", "Mỹ Đình"), ("KH05", "Hoàn Kiếm", "Nội Bài"), ("KH06", "Mỹ Đình", "Nội Bài"),
                ("KH06", "Mỹ Đình", "Nội Bài"), ("KH07", "Cầu Giấy", "Hà Đông")]
    for line in match_lines(requests):
        print(line)
    print(match_v1(requests) == match_v2(requests))
