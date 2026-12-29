"""Tốc độ bốc dỡ nhỏ nhất ở cảng Gemadept: hai giải pháp cùng kết quả (thử lần lượt, tìm nhị phân trên đáp án), đo so sánh."""

import random
import timeit


def make_ships():
    """Có sẵn. Dữ liệu mẫu: các tàu chờ cập bến theo thứ tự, mỗi tàu là (mã tàu, số container)."""
    return [
        ("GMD01", 340),
        ("GMD02", 125),
        ("GMD03", 610),
        ("GMD04", 90),
        ("GMD05", 455),
    ]


def hours_needed(ships, speed):
    """Có sẵn. Tổng số giờ khi bốc dỡ speed container mỗi giờ: mỗi tàu cần ceil(container / speed) giờ, các tàu làm lần lượt."""
    return sum((count + speed - 1) // speed for _, count in ships)


def check_hours(text):
    """Có sẵn. Số giờ là số nguyên từ 1 đến 10000; trả int."""
    t = text.strip()
    if not t.isdigit() or not 1 <= int(t) <= 10000:
        raise ValueError("Số giờ phải là số nguyên từ 1 đến 10000")
    return int(t)


def check_feasible(ships, hours):
    """Báo lỗi khi không có tàu, hoặc khi số giờ ít hơn số tàu (mỗi tàu cần ít nhất 1 giờ)."""
    if len(ships) == 0:
        raise ValueError("Chưa có tàu nào")
    if hours < len(ships):
        raise ValueError(f"Không thể xong {len(ships)} tàu trong {hours} giờ")


def min_speed_v1(ships, hours):
    """Giải pháp 1: thử speed = 1, 2, 3, ... đến khi kịp; trả (speed nhỏ nhất, số lần gọi hours_needed)."""
    check_feasible(ships, hours)
    speed = 1
    checks = 0
    while True:
        checks += 1
        if hours_needed(ships, speed) <= hours:
            return speed, checks
        speed += 1


def min_speed_v2(ships, hours):
    """Giải pháp 2: cùng kết quả; tìm nhị phân trên đoạn tốc độ [1, số container lớn nhất của một tàu].

    Tốc độ càng lớn thì số giờ càng ít (đơn điệu), nên tìm vị trí đầu tiên "kịp". Trả (speed, số lần gọi hours_needed).
    """
    check_feasible(ships, hours)
    lo = 1
    hi = max(count for _, count in ships)
    best = hi
    checks = 0
    while lo <= hi:
        mid = (lo + hi) // 2
        checks += 1
        if hours_needed(ships, mid) <= hours:
            best = mid
            hi = mid - 1
        else:
            lo = mid + 1
    return best, checks


def choose(which):
    """Trả hàm của giải pháp which ("1" hoặc "2")."""
    w = which.strip()
    if w == "1":
        return min_speed_v1
    if w == "2":
        return min_speed_v2
    raise ValueError("Giải pháp phải là 1 hoặc 2")


def add_ship(ships, code, count_text):
    """Thêm tàu vào cuối hàng chờ: mã GMD + 2 chữ số không trùng, số container nguyên 1 đến 5000; trả mã."""
    cleaned_code = code.strip().upper()
    if (
        len(cleaned_code) != 5
        or not cleaned_code.startswith("GMD")
        or not (cleaned_code[3:].isascii() and cleaned_code[3:].isdigit())
    ):
        raise ValueError("Mã tàu phải có dạng GMD và 2 chữ số")

    for existing_code, _ in ships:
        if existing_code == cleaned_code:
            raise ValueError(f"Mã tàu đã có: {cleaned_code}")

    cleaned_count = count_text.strip()
    if not (cleaned_count.isascii() and cleaned_count.isdigit()):
        raise ValueError("Số container phải là số nguyên từ 1 đến 5000")
    count = int(cleaned_count)
    if count < 1 or count > 5000:
        raise ValueError("Số container phải là số nguyên từ 1 đến 5000")

    ships.append((cleaned_code, count))
    return cleaned_code


def fake_ships(rng, count):
    """Có sẵn. count tàu giả, mỗi tàu 1 đến 5000 container."""
    return [("T%05d" % k, rng.randint(1, 5000)) for k in range(count)]


def benchmark(sizes=(100, 200, 400)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2, lần kiểm tra 1, lần kiểm tra 2); số giờ = 3n; hạt giống 20."""
    rng = random.Random(20)
    rows = []
    for n in sizes:
        ships = fake_ships(rng, n)
        hours = 3 * n
        res1 = []
        res2 = []
        ms1 = (
            timeit.timeit(lambda: res1.append(min_speed_v1(ships, hours)), number=1)
            * 1000
        )
        ms2 = (
            timeit.timeit(lambda: res2.append(min_speed_v2(ships, hours)), number=1)
            * 1000
        )
        rows.append((n, ms1, ms2, res1[0][1], res2[0][1]))
    return rows
