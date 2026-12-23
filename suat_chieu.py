"""Nghiệp vụ lịch suất chiếu CGV: sắp xếp, tìm suất và đặt vé."""


def make_shows():
    """Có sẵn. Dữ liệu mẫu theo thứ tự lên lịch."""
    return [["S01", "Lật Mặt 8", "19:30", 3, 42], ["S02", "Doraemon", "09:15", 1, 120],
            ["S03", "Lật Mặt 8", "09:15", 2, 42], ["S04", "Mai", "21:50", 1, 0],
            ["S05", "Doraemon", "14:00", 2, 80], ["S06", "Mai", "19:30", 1, 42]]


def check_criterion(text):
    """Chuẩn hóa và kiểm tra tiêu chí; trả về chuỗi '1', '2' hoặc '3'."""
    criterion = str(text).strip()
    if criterion not in ("1", "2", "3"):
        raise ValueError("Tiêu chí phải là 1, 2 hoặc 3")
    return criterion


def sort_shows(shows, criterion):
    """Trả list mới theo tiêu chí, không làm thay đổi lịch gốc."""
    criterion = check_criterion(criterion)

    if criterion == "1":
        # Giờ tăng dần, sau đó phòng tăng dần.
        return sorted(shows, key=lambda show: (show[2], show[3]))
    if criterion == "2":
        # Chỉ đảo chiều số ghế bằng dấu âm; giờ và phòng vẫn tăng dần.
        return sorted(shows, key=lambda show: (-show[4], show[2], show[3]))

    # Tên phim A-Z, cùng phim thì giờ tăng dần.
    return sorted(shows, key=lambda show: (show[1].casefold(), show[2]))


def find_show(shows, code):
    """Tìm suất theo mã không phân biệt hoa thường."""
    normalized_code = str(code).strip().upper()
    for show in shows:
        if show[0].upper() == normalized_code:
            return show
    raise ValueError(f"Không có suất {normalized_code}")


def book(shows, code, seats_text):
    """Đặt số vé hợp lệ và trả về (mã suất, số ghế còn lại)."""
    show = find_show(shows, code)

    if show[4] <= 0:
        raise ValueError(f"Suất {show[0]} đã hết vé")

    try:
        # Chỉ chấp nhận số nguyên dạng văn bản, không nhận 2.5 hay chuỗi rỗng.
        seats = int(str(seats_text).strip())
    except (TypeError, ValueError):
        raise ValueError(f"Số vé phải từ 1 đến {show[4]}")

    if seats < 1 or seats > show[4]:
        raise ValueError(f"Số vé phải từ 1 đến {show[4]}")

    show[4] -= seats
    return show[0], show[4]


def still_open(shows):
    """Trả list mới gồm các suất còn vé, theo giờ tăng rồi phòng tăng."""
    available = [show for show in shows if show[4] > 0]
    return sorted(available, key=lambda show: (show[2], show[3]))
