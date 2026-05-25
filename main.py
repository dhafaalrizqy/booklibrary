import pandas as pd
import time


# ==================================================
# KONFIGURASI FILE DATASET
# ==================================================

DATASET_FILE = "book_details.csv"


# ==================================================
# NORMALISASI DATA
# ==================================================

def normalize_text(value):
    return str(value).lower().strip()


def normalize_isbn(value):
    value = str(value).strip()

    if value.lower() in ["nan", "none", "unknown"]:
        return ""

    # Mengatasi ISBN yang terbaca seperti 9781234567890.0
    if value.endswith(".0"):
        value = value[:-2]

    return "".join(ch for ch in value if ch.isdigit())


# ==================================================
# INPUT MENU TANPA ENTER
# ==================================================

def get_menu_choice():
    print("\nTekan angka menu [1-7]: ", end="", flush=True)

    try:
        import msvcrt

        key = msvcrt.getch()

        try:
            choice = key.decode("utf-8")
        except UnicodeDecodeError:
            choice = ""

        print(choice)
        return choice.strip()

    except Exception:
        return input().strip()


# ==================================================
# MEMBACA DATASET
# ==================================================

def load_dataset():
    try:
        df = pd.read_csv(DATASET_FILE, dtype=str)

        print("Dataset berhasil dibaca.")
        print(f"Jumlah data awal: {len(df)}")

        print("\nKolom yang tersedia:")
        for i, col in enumerate(df.columns, start=1):
            print(f"{i}. {col}")

        return df

    except FileNotFoundError:
        print(f"File '{DATASET_FILE}' tidak ditemukan.")
        print("Pastikan file book_details.csv berada satu folder dengan main.py.")
        exit()

    except Exception as error:
        print("Terjadi kesalahan saat membaca dataset.")
        print(error)
        exit()


# ==================================================
# PREPROCESSING DATASET
# ==================================================

def preprocess_data(df):
    df = df.copy()

    required_columns = [
        "ISBN_13",
        "Title",
        "Authors",
        "Publisher",
        "Categories",
        "Published Date"
    ]

    for col in required_columns:
        if col not in df.columns:
            print(f"Kolom wajib '{col}' tidak ditemukan pada dataset.")
            exit()

    df = df.fillna("unknown")

    df["Title"] = df["Title"].astype(str).str.strip()
    df["Authors"] = df["Authors"].astype(str).str.strip()
    df["Publisher"] = df["Publisher"].astype(str).str.strip()
    df["Categories"] = df["Categories"].astype(str).str.strip()

    # Membuat kolom normalisasi ISBN_13
    df["ISBN_13_KEY"] = df["ISBN_13"].apply(normalize_isbn)

    # Membuat kolom normalisasi Title
    df["TITLE_KEY"] = df["Title"].apply(normalize_text)

    # Membuat kolom Year
    df["Year"] = (
        df["Published Date"]
        .astype(str)
        .str.extract(r"(\d{4})", expand=False)
        .fillna("unknown")
    )

    # Hapus data yang ISBN_13 kosong
    df = df[df["ISBN_13_KEY"] != ""]

    # Hapus data yang judul kosong
    df = df[df["Title"] != ""]

    df = df.reset_index(drop=True)

    print("\nPreprocessing selesai.")
    print(f"Jumlah data setelah preprocessing: {len(df)}")

    return df


# ==================================================
# DATA STRUCTURING
# ==================================================

def prepare_sorted_data(df):
    books = df.to_dict("records")

    # Sorting berdasarkan ISBN_13
    books_by_isbn = sorted(
        books,
        key=lambda x: str(x["ISBN_13_KEY"])
    )

    # Sorting berdasarkan Title
    books_by_title = sorted(
        books,
        key=lambda x: str(x["TITLE_KEY"])
    )

    return books, books_by_isbn, books_by_title


# ==================================================
# BINARY SEARCH UNTUK ISBN_13
# DECREASE AND CONQUER
# ==================================================

def binary_search_isbn(data, target_isbn):
    left = 0
    right = len(data) - 1
    steps = 0

    target = normalize_isbn(target_isbn)

    while left <= right:
        steps += 1

        # Mencari posisi tengah
        mid = (left + right) // 2
        current = str(data[mid]["ISBN_13_KEY"])

        if current == target:
            return data[mid], steps

        elif current < target:
            # Ruang pencarian dikurangi ke bagian kanan
            left = mid + 1

        else:
            # Ruang pencarian dikurangi ke bagian kiri
            right = mid - 1

    return None, steps


# ==================================================
# BINARY SEARCH UNTUK TITLE
# DECREASE AND CONQUER
# ==================================================

def binary_search_title(data, target_title):
    left = 0
    right = len(data) - 1
    steps = 0

    target = normalize_text(target_title)

    while left <= right:
        steps += 1

        # Mencari posisi tengah
        mid = (left + right) // 2
        current = str(data[mid]["TITLE_KEY"])

        if current == target:
            return data[mid], steps

        elif current < target:
            # Ruang pencarian dikurangi ke bagian kanan
            left = mid + 1

        else:
            # Ruang pencarian dikurangi ke bagian kiri
            right = mid - 1

    return None, steps


# ==================================================
# DISPLAY DETAIL BUKU
# ==================================================

def display_book(book):
    print("\nDetail Buku")
    print("=" * 60)
    print("ISBN_13        :", book.get("ISBN_13", "unknown"))
    print("Title          :", book.get("Title", "unknown"))
    print("Authors        :", book.get("Authors", "unknown"))
    print("Publisher      :", book.get("Publisher", "unknown"))
    print("Categories     :", book.get("Categories", "unknown"))
    print("Published Date :", book.get("Published Date", "unknown"))
    print("Year           :", book.get("Year", "unknown"))
    print("=" * 60)


# ==================================================
# DISPLAY DAFTAR BUKU
# ==================================================

def display_book_list(data, limit=10):
    print(f"\nMenampilkan {limit} buku pertama:")
    print("=" * 60)

    for i, book in enumerate(data[:limit], start=1):
        print(f"{i}. {book.get('Title', 'unknown')}")
        print(f"   ISBN_13 : {book.get('ISBN_13', 'unknown')}")
        print(f"   Authors : {book.get('Authors', 'unknown')}")
        print()

    print("=" * 60)


# ==================================================
# PENGUJIAN OTOMATIS ISBN_13
# ==================================================

def automatic_test_isbn(data):
    print("\n=== PENGUJIAN OTOMATIS BINARY SEARCH ISBN_13 ===")

    if len(data) == 0:
        print("Data kosong.")
        return

    test_isbns = [
        data[0]["ISBN_13"],
        data[len(data) // 2]["ISBN_13"],
        data[-1]["ISBN_13"]
    ]

    for i, isbn in enumerate(test_isbns, start=1):
        print(f"\nPengujian ke-{i}")
        print(f"ISBN_13 dicari: {isbn}")

        start_time = time.perf_counter()

        result, steps = binary_search_isbn(
            data=data,
            target_isbn=isbn
        )

        end_time = time.perf_counter()

        if result:
            print("Status: Buku ditemukan")
            print("Title :", result.get("Title", "unknown"))
        else:
            print("Status: Buku tidak ditemukan")

        print(f"Jumlah langkah: {steps}")
        print(f"Waktu eksekusi: {end_time - start_time:.8f} detik")


# ==================================================
# PENGUJIAN OTOMATIS TITLE
# ==================================================

def automatic_test_title(data):
    print("\n=== PENGUJIAN OTOMATIS BINARY SEARCH TITLE ===")

    if len(data) == 0:
        print("Data kosong.")
        return

    test_titles = [
        data[0]["Title"],
        data[len(data) // 2]["Title"],
        data[-1]["Title"]
    ]

    for i, title in enumerate(test_titles, start=1):
        print(f"\nPengujian ke-{i}")
        print(f"Judul dicari: {title}")

        start_time = time.perf_counter()

        result, steps = binary_search_title(
            data=data,
            target_title=title
        )

        end_time = time.perf_counter()

        if result:
            print("Status: Buku ditemukan")
            print("Title :", result.get("Title", "unknown"))
            print("Authors :", result.get("Authors", "unknown"))
        else:
            print("Status: Buku tidak ditemukan")

        print(f"Jumlah langkah Binary Search: {steps}")
        print(f"Waktu eksekusi: {end_time - start_time:.8f} detik")


# ==================================================
# MENU UTAMA
# ==================================================

def show_menu():
    print("\n=== SISTEM PENCARIAN BUKU PERPUSTAKAAN DIGITAL ===")
    print("1. Tampilkan daftar buku")
    print("2. Cari buku berdasarkan ISBN_13")
    print("3. Cari buku berdasarkan judul lengkap")
    print("4. Pengujian otomatis Binary Search ISBN_13")
    print("5. Pengujian otomatis Binary Search Title")
    print("6. Informasi algoritma")
    print("7. Keluar")


# ==================================================
# INFORMASI ALGORITMA
# ==================================================

def show_algorithm_info():
    print("\n=== INFORMASI ALGORITMA ===")
    print("Algoritma yang digunakan adalah Binary Search.")
    print("Binary Search termasuk strategi Decrease and Conquer.")
    print()
    print("Implementasi dalam sistem:")
    print()
    print("1. ISBN_13")
    print("   - Data diurutkan berdasarkan ISBN_13.")
    print("   - Cocok karena ISBN biasanya unik.")
    print("   - Hasil pencarian biasanya satu buku.")
    print()
    print("2. Title")
    print("   - Data diurutkan berdasarkan Title atau judul buku.")
    print("   - Pencarian harus menggunakan judul lengkap.")
    print("   - Cocok untuk sistem perpustakaan digital karena pengguna")
    print("     sering mencari buku berdasarkan judul.")
    print()
    print("Prinsip Decrease and Conquer:")
    print("   - Algoritma mengambil elemen tengah.")
    print("   - Jika data belum ditemukan, setengah ruang pencarian dibuang.")
    print("   - Proses berulang sampai data ditemukan atau ruang pencarian habis.")
    print()
    print("Potongan kode utama:")
    print("   mid = (left + right) // 2")
    print("   left = mid + 1")
    print("   right = mid - 1")
    print()
    print("Kompleksitas Binary Search: O(log n)")
    print("Syarat utama: data harus sudah terurut berdasarkan kolom yang dicari.")


# ==================================================
# PROGRAM UTAMA
# ==================================================

def main():
    print("==============================================")
    print("IMPLEMENTASI DECREASE AND CONQUER")
    print("PENCARIAN BUKU PADA SISTEM PERPUSTAKAAN DIGITAL")
    print("MENGGUNAKAN BINARY SEARCH")
    print("==============================================")

    df = load_dataset()
    df = preprocess_data(df)

    books, books_by_isbn, books_by_title = prepare_sorted_data(df)

    print("\nProgram siap digunakan.")

    while True:
        show_menu()
        choice = get_menu_choice()

        if choice == "1":
            display_book_list(books, limit=10)
            input("\nTekan Enter untuk kembali ke menu...")

        elif choice == "2":
            print("\n=== CARI BUKU BERDASARKAN ISBN_13 ===")
            print("Contoh: pilih menu 1 untuk melihat ISBN_13 buku.")

            target_isbn = input("Masukkan ISBN_13: ")

            start_time = time.perf_counter()

            result, steps = binary_search_isbn(
                data=books_by_isbn,
                target_isbn=target_isbn
            )

            end_time = time.perf_counter()

            if result:
                print("\nStatus: Buku ditemukan.")
                display_book(result)
            else:
                print("\nStatus: Buku tidak ditemukan.")
                print("Pastikan ISBN_13 diketik dengan benar.")

            print(f"Jumlah langkah Binary Search: {steps}")
            print(f"Waktu eksekusi: {end_time - start_time:.8f} detik")

            input("\nTekan Enter untuk kembali ke menu...")

        elif choice == "3":
            print("\n=== CARI BUKU BERDASARKAN JUDUL LENGKAP ===")
            print("Pencarian judul harus exact match.")
            print("Contoh: ketik judul buku sama seperti yang ada di daftar buku.")

            target_title = input("Masukkan judul buku lengkap: ")

            start_time = time.perf_counter()

            result, steps = binary_search_title(
                data=books_by_title,
                target_title=target_title
            )

            end_time = time.perf_counter()

            if result:
                print("\nStatus: Buku ditemukan.")
                display_book(result)
            else:
                print("\nStatus: Buku tidak ditemukan.")
                print("Pastikan judul diketik sama seperti dataset.")

            print(f"Jumlah langkah Binary Search: {steps}")
            print(f"Waktu eksekusi: {end_time - start_time:.8f} detik")

            input("\nTekan Enter untuk kembali ke menu...")

        elif choice == "4":
            automatic_test_isbn(books_by_isbn)
            input("\nTekan Enter untuk kembali ke menu...")

        elif choice == "5":
            automatic_test_title(books_by_title)
            input("\nTekan Enter untuk kembali ke menu...")

        elif choice == "6":
            show_algorithm_info()
            input("\nTekan Enter untuk kembali ke menu...")

        elif choice == "7":
            print("\nProgram selesai.")
            break

        else:
            print("\nPilihan tidak valid.")
            print("Tekan angka 1 sampai 7.")
            input("\nTekan Enter untuk kembali ke menu...")


if __name__ == "__main__":
    main()
