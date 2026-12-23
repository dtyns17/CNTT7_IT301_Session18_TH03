# PHÂN TÍCH VÀ THIẾT KẾ — CGV Showtimes CLI

## 1. Input / Output của từng chức năng

| Chức năng | Input | Output khi hợp lệ | Trường hợp lỗi / bẫy |
|---|---|---|---|
| Xem lịch theo tiêu chí | Chuỗi tiêu chí `1`, `2` hoặc `3` | In danh sách suất đã sắp xếp theo tiêu chí; mỗi dòng gồm mã, giờ, phòng, phim, ghế trống | Giá trị khác `1`, `2`, `3` (kể cả rỗng) phát sinh `ValueError` với nội dung `Tiêu chí phải là 1, 2 hoặc 3`; lịch gốc không đổi |
| Đặt vé | Mã suất và số vé dạng chuỗi | Trừ số ghế trống và trả `(mã suất, ghế còn lại)`; menu in `Đã đặt vé suất <mã>, còn <n> ghế` | Mã không tồn tại: `Không có suất <mã>`; suất 0 ghế: `Suất <mã> đã hết vé`; số vé không phải số nguyên, nhỏ hơn 1 hoặc lớn hơn ghế trống: `Số vé phải từ 1 đến <ghế trống>` |
| Xem suất còn vé | Không cần input | In các suất có ghế trống lớn hơn 0 theo tiêu chí 1 | Suất vừa được đặt hết vé bị loại khỏi kết quả |
| Thoát | Lựa chọn `4` | In `Tạm biệt!` và kết thúc vòng lặp | Lựa chọn menu khác 1–4 báo `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` rồi tiếp tục |

Mã suất được chuẩn hóa bằng `strip().upper()`, vì vậy `s02`, ` S02 ` và `S02` là cùng một mã. Các hàm nghiệp vụ trong `suat_chieu.py` không gọi `input()` hoặc `print()`; phần giao tiếp với người dùng nằm trong `main.py`.

## 2. Luồng chương trình

1. Khởi tạo dữ liệu một lần bằng `make_shows()`.
2. Hiển thị menu chính và đọc lựa chọn.
3. Nếu chọn 1, hiển thị menu tiêu chí, gọi `sort_shows()` và in list kết quả. Nếu tiêu chí sai, in lỗi và quay lại menu chính.
4. Nếu chọn 2, đọc mã suất và số vé, gọi `book()`. Nếu hợp lệ, cập nhật số ghế trong dữ liệu gốc và in số ghế còn lại; nếu sai, in lỗi và quay lại menu.
5. Nếu chọn 3, gọi `still_open()` rồi in các suất còn vé.
6. Nếu chọn 4, in lời chào tạm biệt và kết thúc. Lựa chọn menu không hợp lệ không làm chương trình dừng.

Mã giả:

```text
shows = make_shows()
lặp vô hạn:
    in menu, đọc choice
    nếu choice == 1:
        đọc criterion
        thử: in sort_shows(shows, criterion)
        nếu lỗi: in "Lỗi: ..."
    nếu choice == 2:
        đọc code và số vé
        thử: gọi book(), in mã và ghế còn
        nếu lỗi: in "Lỗi: ..."
    nếu choice == 3:
        in still_open(shows)
    nếu choice == 4:
        in "Tạm biệt!", thoát vòng lặp
    nếu không:
        in thông báo lựa chọn không hợp lệ
```

## 3. Khóa tuple của ba tiêu chí và chạy tay tiêu chí 2

Các suất có cấu trúc `[mã, phim, giờ, phòng, ghế_trống]`.

- Tiêu chí 1: `key = (giờ, phòng)` tương ứng `(show[2], show[3])`.
- Tiêu chí 2: `key = (-ghế_trống, giờ, phòng)` tương ứng `(-show[4], show[2], show[3])`. Dấu âm làm số ghế lớn hơn có khóa nhỏ hơn, trong khi giờ và phòng vẫn tăng dần.
- Tiêu chí 3: `key = (tên_phim, giờ)` tương ứng `(show[1].casefold(), show[2])`. `casefold()` hỗ trợ so sánh chữ không phân biệt hoa thường.

Python so sánh tuple theo thứ tự từ trái sang phải. Nó so sánh phần tử thứ nhất trước; nếu bằng nhau thì so sánh phần tử thứ hai; nếu vẫn bằng thì tiếp tục phần tử thứ ba. Vì thế, ở tiêu chí 2, số ghế quyết định trước, sau đó mới đến giờ và phòng.

| Mã | Ghế trống | Giờ | Phòng | Khóa tiêu chí 2 |
|---|---:|---|---:|---|
| S01 | 42 | 19:30 | 3 | `(-42, "19:30", 3)` |
| S02 | 120 | 09:15 | 1 | `(-120, "09:15", 1)` |
| S03 | 42 | 09:15 | 2 | `(-42, "09:15", 2)` |
| S04 | 0 | 21:50 | 1 | `(0, "21:50", 1)` |
| S05 | 80 | 14:00 | 2 | `(-80, "14:00", 2)` |
| S06 | 42 | 19:30 | 1 | `(-42, "19:30", 1)` |

Sắp xếp tăng dần theo các tuple trên cho kết quả:

1. S02 — `(-120, "09:15", 1)`
2. S05 — `(-80, "14:00", 2)`
3. S03 — `(-42, "09:15", 2)`
4. S06 — `(-42, "19:30", 1)`
5. S01 — `(-42, "19:30", 3)`
6. S04 — `(0, "21:50", 1)`

Do đó thứ tự mã là **S02, S05, S03, S06, S01, S04**.

## 4. Vì sao `(ghế_trống, giờ, phòng)` với `reverse=True` sai?

`reverse=True` đảo chiều so sánh của **toàn bộ tuple**, không chỉ riêng số ghế. Với khóa `(ghế_trống, giờ, phòng)`, nhóm cùng 42 ghế sẽ được xếp giờ giảm dần; hai suất 19:30 đứng trước suất 09:15. Trong nhóm 19:30, phòng 3 cũng đứng trước phòng 1.

Kết quả sai cụ thể là **S01, S06, S03** trong nhóm 42 ghế, thay vì đúng phải là **S03, S06, S01**. Cách đúng là dùng khóa `(-ghế_trống, giờ, phòng)` và không truyền `reverse=True`.

## 5. Big-O, `sorted()` và `list.sort()`

- `sort_shows()` gọi `sorted()` đúng một lần. Với `n` suất, độ phức tạp thời gian trung bình và xấu nhất của sắp xếp là **O(n log n)**; khóa tuple được tạo và so sánh trong quá trình sắp xếp. Bộ nhớ phụ để tạo list mới là **O(n)**.
- Với 20.000 suất, `O(n log n)` phù hợp hơn nhiều so với các thuật toán bậc hai như `O(n²)`. Hàm không sắp xếp lặp lại và không thay đổi list đầu vào.
- `sorted(iterable, key=...)` trả về **một list mới**, vì vậy dữ liệu lịch gốc vẫn giữ nguyên thứ tự ban đầu.
- `list.sort(key=...)` sắp xếp trực tiếp list đang có và trả về `None`. Gán `shows = shows.sort(...)` sẽ khiến `shows` thành `None`; ngoài ra, dùng `.sort()` sẽ vi phạm yêu cầu bảo toàn lịch gốc.
