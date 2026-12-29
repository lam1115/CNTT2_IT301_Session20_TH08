"""Chương trình menu dòng lệnh tính tốc độ bốc dỡ Gemadept. Chạy: python main.py"""
from toc_do_boc_do import make_ships, hours_needed, check_hours, choose, add_ship, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== GEMADEPT - TỐC ĐỘ BỐC DỠ NHỎ NHẤT =====")
    print("1. Xem hàng chờ cập bến")
    print("2. Thêm tàu")
    print("3. Chọn giải pháp")
    print("4. Tìm tốc độ nhỏ nhất")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    ships = make_ships()
    algo_num = "2"

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()

        if choice == "1":
            for code, count in ships:
                print(f"{code} | {count} container")
        elif choice == "2":
            code = input("Mã tàu: ")
            count_text = input("Số container: ")
            try:
                added = add_ship(ships, code, count_text)
                print(f"Đã thêm {added}")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "3":
            print("1. Thử lần lượt")
            print("2. Tìm nhị phân trên tốc độ")
            which = input("Chọn giải pháp (1-2): ")
            try:
                choose(which)
                algo_num = which.strip()
                print(f"Đang dùng giải pháp {algo_num}")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "4":
            hours_text = input("Số giờ cho phép: ")
            try:
                hours = check_hours(hours_text)
                solver = choose(algo_num)
                speed, checks = solver(ships, hours)
                total_hours = 0
                for code, count in ships:
                    ship_hours = (count + speed - 1) // speed
                    total_hours += ship_hours
                    print(f"{code} | {count} container | {ship_hours} giờ")
                print(f"Tốc độ nhỏ nhất: {speed} container/giờ, tổng {total_hours}/{hours} giờ")
                print(f"Giải pháp {algo_num}: {checks} lần kiểm tra")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "5":
            rows = benchmark()
            print("n | giải pháp 1 (ms) | giải pháp 2 (ms) | kiểm tra 1 | kiểm tra 2")
            for n, ms1, ms2, c1, c2 in rows:
                print(f"{n} | {ms1:.1f} | {ms2:.1f} | {c1} | {c2}")
        elif choice == "6":
            print("Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
