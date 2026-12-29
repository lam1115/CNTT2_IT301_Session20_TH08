# Phân tích và thiết kế: tốc độ bốc dỡ Gemadept

## 1. Input / Output

| Chức năng                | Dữ liệu nhập (kiểu)                                                                         | Kết quả in ra khi hợp lệ                                                                                                                                 | Thông báo trong các bẫy                                                                                                                                                                                                                                                                        |
| ------------------------ | ------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1 (Xem hàng chờ cập bến) | Chọn `"1"` (`str`)                                                                          | In từng tàu theo thứ tự cập bến dạng `<mã> \| <số> container`.                                                                                           | Hàng chờ rỗng `[]` không in dòng nào.                                                                                                                                                                                                                                                          |
| 2 (Thêm tàu)             | `code: str` (`GMD` + 2 chữ số, không phân biệt hoa/thường) và `count_text: str` (`1..5000`) | Chuẩn hóa chữ hoa, thêm `(code, count)` vào cuối hàng chờ và in `Đã thêm <mã>`.                                                                          | Sai định dạng mã -> `Lỗi: Mã tàu phải có dạng GMD và 2 chữ số`.<br>Trùng mã -> `Lỗi: Mã tàu đã có: <mã>`.<br>Số container sai / ngoài `1..5000` -> `Lỗi: Số container phải là số nguyên từ 1 đến 5000`.                                                                                        |
| 3 (Chọn giải pháp)       | `which: str` (`"1"` hoặc `"2"`)                                                             | Cập nhật giải pháp đang dùng (mặc định ban đầu `"2"`) và in `Đang dùng giải pháp <1 hoặc 2>`.                                                            | Nhập khác `"1"`, `"2"` -> `Lỗi: Giải pháp phải là 1 hoặc 2` (giữ nguyên giải pháp hiện tại).                                                                                                                                                                                                   |
| 4 (Tìm tốc độ nhỏ nhất)  | `hours_text: str` (`1..10000`)                                                              | In số giờ từng tàu `<mã> \| <c> container \| <h> giờ`, dòng `Tốc độ nhỏ nhất: <s> container/giờ, tổng <h>/<T> giờ` và `Giải pháp <g>: <k> lần kiểm tra`. | **Bẫy 1**: `s` kịp, `s - 1` không kịp.<br>**Bẫy 2** (`T == len(ships)`): `s = max(container)`.<br>**Bẫy 3**: `hours < len(ships)` -> `Lỗi: Không thể xong <n> tàu trong <T> giờ`; `ships == []` -> `Lỗi: Chưa có tàu nào`; ngoài `1..10000` -> `Lỗi: Số giờ phải là số nguyên từ 1 đến 10000`. |
| 5 (Đo so sánh)           | Chọn `"5"` (`str`)                                                                          | In bảng 5 cột `n \| giải pháp 1 (ms) \| giải pháp 2 (ms) \| kiểm tra 1 \| kiểm tra 2` với `n = 100, 200, 400` (`T = 3n`).                                | **Bẫy 4 & Bẫy 5**: 100.000 tàu hoàn thành trong `< 3` giây và `<= 13` lần kiểm tra.                                                                                                                                                                                                            |
| 6 & Menu sai             | Chọn `"6"` hoặc lựa chọn khác `1–6`                                                         | Chọn `"6"` in `Tạm biệt!` và thoát.                                                                                                                      | Nhập sai menu chính in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` và lặp lại menu.                                                                                                                                                                                                  |

## 2. Luồng chương trình

```plaintext
BẮT ĐẦU main():
    ships <- make_ships()     // 5 tàu mẫu: GMD01..GMD05
    algo_num <- "2"           // Mặc định dùng Giải pháp 2

    LẶP VÔ HẠN:
        Hiển thị menu chính (1..6)
        Đọc choice (xóa khoảng trắng hai đầu)

        NẾU choice == "1": Duyệt ships và in "<mã> | <container> container".
        NGƯỢC LẠI NẾU choice == "2": Đọc code, count_text -> thử add_ship -> in "Đã thêm <mã>" hoặc "Lỗi: ...".
        NGƯỢC LẠI NẾU choice == "3": Hiện menu phụ (1..2), đọc which -> thử choose(which) -> cập nhật algo_num hoặc in "Lỗi: ...".
        NGƯỢC LẠI NẾU choice == "4": Đọc hours_text -> thử check_hours -> gọi choose(algo_num)(ships, hours) -> in từng tàu, tốc độ nhỏ nhất và số lần kiểm tra; lỗi thì in "Lỗi: ...".
        NGƯỢC LẠI NẾU choice == "5": Gọi benchmark() -> in bảng so sánh thời gian và số lần kiểm tra.
        NGƯỢC LẠI NẾU choice == "6": In "Tạm biệt!" -> THOÁT VÒNG LẶP.
        NGƯỢC LẠI: In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6."
KẾT THÚC
```

## 3. Hai giải pháp: ý tưởng, tính đơn điệu, mã giả

### Tính đơn điệu và đoạn tìm kiếm `[1, tàu lớn nhất]`

- Bảng kiểm chứng `hours_needed(ships, speed)` trên dữ liệu mẫu `[340, 125, 610, 90, 455]`:

| Tốc độ `speed` | Số giờ từng tàu       | Tổng `hours_needed` | Kịp `20` giờ? |
| -------------- | --------------------- | ------------------- | ------------- |
| `50`           | `7 + 3 + 13 + 2 + 10` | `35`                | Không         |
| `89`           | `4 + 2 + 7 + 2 + 6`   | `21`                | Không         |
| `90`           | `4 + 2 + 7 + 1 + 6`   | `20`                | Có            |
| `150`          | `3 + 1 + 5 + 1 + 4`   | `14`                | Có            |
| `610`          | `1 + 1 + 1 + 1 + 1`   | `5`                 | Có            |

- **Tính đơn điệu:** Khi `speed` tăng thì `(c + speed - 1) // speed` không bao giờ tăng (giảm dần hoặc giữ nguyên), do đó `hours_needed(ships, speed)` là **hàm giảm đơn điệu** theo `speed`.
- **Vì sao đoạn tìm là `[1, M]`** (với `M = max(count)` là số container của tàu lớn nhất):
  - Tốc độ nguyên dương nhỏ nhất có thể là `1`.
  - Ở tốc độ `speed = M`, mỗi tàu đều có `count <= M`, nên mọi tàu chỉ mất đúng `1` giờ -> tổng số giờ bằng `len(ships)`. Nếu bài toán khả thi (`hours >= len(ships)`), tốc độ `M` **chắc chắn kịp**; tăng tốc độ lớn hơn `M` không thể giảm số giờ xuống dưới `len(ships)`, nên đáp án nhỏ nhất luôn nằm trong `[1, M]`.

### Giải pháp 1 (`min_speed_v1` — Thử tuần tự)

- **Ý tưởng:** Kiểm tra tính khả thi (`ships` khác rỗng và `hours >= len(ships)`), sau đó thử lần lượt `speed = 1, 2, 3, ...` cho tới giá trị đầu tiên thỏa `hours_needed(ships, speed) <= hours`.
- **Mã giả:**
  ```plaintext
  HÀM min_speed_v1(ships, hours):
      check_feasible(ships, hours)
      speed <- 1, checks <- 0
      LẶP:
          checks <- checks + 1
          NẾU hours_needed(ships, speed) <= hours THÌ TRẢ VỀ (speed, checks)
          speed <- speed + 1
  ```

### Giải pháp 2 (`min_speed_v2` — Tìm nhị phân trên đáp án)

- **Ý tưởng:** Tìm nhị phân giá trị `speed` nhỏ nhất trên đoạn `[1, M]` thỏa mãn điều kiện đơn điệu `hours_needed(ships, speed) <= hours`.
- **Mã giả:**
  ```plaintext
  HÀM min_speed_v2(ships, hours):
      check_feasible(ships, hours)
      lo <- 1, hi <- max(count trong ships), best <- hi, checks <- 0
      TRONG KHI lo <= hi:
          mid <- (lo + hi) // 2
          checks <- checks + 1
          NẾU hours_needed(ships, mid) <= hours THÌ:
              best <- mid
              hi <- mid - 1
          NGƯỢC LẠI:
              lo <- mid + 1
      TRẢ VỀ (best, checks)
  ```

## 4. Giải pháp 2: bất biến, chạy tay 20 giờ

- **Các bước giải thuật:**
  1. Kiểm tra `check_feasible(ships, hours)`.
  2. Đặt `lo = 1`, `hi = max(count)`, `best = hi`, `checks = 0`.
  3. Trong khi `lo <= hi`: lấy `mid = (lo + hi) // 2`, tăng `checks += 1`. Nếu `hours_needed(ships, mid) <= hours` thì cập nhật `best = mid` và thu hẹp `hi = mid - 1` để tìm tốc độ nhỏ hơn; ngược lại đặt `lo = mid + 1`.
  4. Trả về `(best, checks)`.
- **Bất biến của `best`:** Tại mọi thời điểm trước và sau mỗi lượt lặp, `best` luôn là một tốc độ hợp lệ (`hours_needed(ships, best) <= hours`), và mọi tốc độ hợp lệ nhỏ hơn `best` (nếu có) đều phải nằm trong `[lo, hi]`. Khi `lo > hi`, không còn ứng viên nào nhỏ hơn `best`, nên `best` chính là tốc độ nhỏ nhất.

### Chạy tay với `ships = [340, 125, 610, 90, 455]`, `hours = 20`

Khởi tạo: `lo = 1`, `hi = 610`, `best = 610`, `checks = 0`.

| Lượt | `lo` | `hi`  | `mid` | `hours_needed(ships, mid)` | Kịp (`<= 20`)? | `best` | Cập nhật biên |
| ---- | ---- | ----- | ----- | -------------------------- | -------------- | ------ | ------------- |
| 1    | `1`  | `610` | `305` | `8`                        | Có             | `305`  | `hi = 304`    |
| 2    | `1`  | `304` | `152` | `13`                       | Có             | `152`  | `hi = 151`    |
| 3    | `1`  | `151` | `76`  | `24`                       | Không          | `152`  | `lo = 77`     |
| 4    | `77` | `151` | `114` | `16`                       | Có             | `114`  | `hi = 113`    |
| 5    | `77` | `113` | `95`  | `19`                       | Có             | `95`   | `hi = 94`     |
| 6    | `77` | `94`  | `85`  | `22`                       | Không          | `95`   | `lo = 86`     |
| 7    | `86` | `94`  | `90`  | `20`                       | Có             | `90`   | `hi = 89`     |
| 8    | `86` | `89`  | `87`  | `22`                       | Không          | `90`   | `lo = 88`     |
| 9    | `88` | `89`  | `88`  | `21`                       | Không          | `90`   | `lo = 89`     |
| 10   | `89` | `89`  | `89`  | `21`                       | Không          | `90`   | `lo = 90`     |

`lo = 90 > hi = 89` -> kết thúc, trả về **`(90, 10)`**.

## 5. So sánh 5 tiêu chí và số đo

Gọi `n = len(ships)` là số tàu và `M = max(count)` là số container lớn nhất của một tàu (`M <= 5000`):

| Tiêu chí                  | Giải pháp 1 (`min_speed_v1`)                                                                 | Giải pháp 2 (`min_speed_v2`)                                                                     |
| ------------------------- | -------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| Tốc độ (Big-O, số đo)     | `O(s * n)` (xấu nhất `O(M * n)`) — ở `n = 400` mất **`20.4 ms`** với **`962`** lần kiểm tra. | `O(n log M)` — ở `n = 400` chỉ mất **`0.3 ms`** với **`12`** lần kiểm tra (nhanh hơn `~68` lần). |
| Bộ nhớ phụ                | `O(1)`.                                                                                      | `O(1)`.                                                                                          |
| Độ dễ đọc                 | Trực quan tuyệt đối (thử tăng dần từng đơn vị cho tới khi kịp).                              | Ngắn gọn, cần nắm nguyên lý bất biến `best` và tính đơn điệu.                                    |
| Dễ bảo trì                | Dễ sửa điều kiện kiểm tra nhưng khó mở rộng khi ngưỡng tốc độ lớn.                           | Tách rõ `check_feasible` và điều kiện đơn điệu, mở rộng dễ dàng khi `M` tăng lên hàng triệu.     |
| Phù hợp bối cảnh cao điểm | **Không phù hợp** (`100.000` tàu phải gọi `hours_needed` gần `1.000` lần).                   | **Rất phù hợp** (`100.000` tàu chỉ cần tối đa `13` lần kiểm tra, hoàn thành dưới `3` giây).      |

Phiên bản Python, máy đo: **Python `3.14.5`**, hệ điều hành **Windows 11 (`10.0.26300`)**, CPU **`Intel64 Family 6 Model 186 Stepping 2`**.

| n   | Giải pháp 1 (ms) | Giải pháp 2 (ms) | Kiểm tra 1 | Kiểm tra 2 |
| --- | ---------------- | ---------------- | ---------- | ---------- |
| 100 | `4.8`            | `0.1`            | `894`      | `13`       |
| 200 | `9.9`            | `0.1`            | `934`      | `12`       |
| 400 | `20.4`           | `0.3`            | `962`      | `12`       |

## 6. Lựa chọn

Chọn **Giải pháp 2 (`min_speed_v2`)** làm giải pháp chính cho hệ thống điều độ cảng Gemadept. Khi `n` tăng gấp đôi từ `100` lên `400` tàu, số lần kiểm tra của Giải pháp 1 luôn gần `1.000` lần (`894 -> 962`) khiến thời gian tăng tuyến tính theo `n * M` (`20.4 ms` ở `400` tàu), trong khi Giải pháp 2 giữ số lần kiểm tra ở mức hằng số logarit (`12–13` lần, `<= ceil(log2(5000)) = 13`) và chỉ mất `0.3 ms`, bảo đảm xử lý mượt `100.000` tàu vào giờ cao điểm với cùng mức bộ nhớ `O(1)`.
