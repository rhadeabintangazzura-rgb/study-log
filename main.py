import json
from datetime import datetime, timedelta

catatan = []

DATA_FILE = 'catatan.json'

def simpan_data():
    """Simpan list `catatan` ke file JSON."""
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(catatan, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Gagal menyimpan data: {e}")


def muat_data():
    """Muat data dari file JSON jika tersedia. Konversi tipe dasar jika diperlukan."""
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        if isinstance(data, list):
            for item in data:
                if not isinstance(item, dict):
                    continue
                mapel = str(item.get('mapel', '')).strip()
                topik = str(item.get('topik', '')).strip()
                try:
                    durasi = int(item.get('durasi_menit', 0))
                except Exception:
                    durasi = 0
                tanggal = item.get('tanggal')
                catatan.append({'mapel': mapel, 'topik': topik, 'durasi_menit': durasi, 'tanggal': tanggal})
            print(f"Muat {len(catatan)} catatan dari {DATA_FILE}.")
    except FileNotFoundError:
        # belum ada file, tidak apa-apa
        return
    except json.JSONDecodeError:
        print(f"File {DATA_FILE} rusak atau bukan JSON. Lewati pemuatan.")
    except Exception as e:
        print(f"Gagal memuat data: {e}")


def tambah_catatan():
    """Minta input mapel, topik, durasi (menit) dan simpan ke list `catatan`.
    Struktur tiap catatan: {'mapel': str, 'topik': str, 'durasi_menit': int, 'tanggal': str ISO}
    """
    mapel = input("Masukkan nama mata pelajaran: ").strip()
    topik = input("Masukkan topik: ").strip()

    # Validasi durasi supaya berupa bilangan bulat positif
    while True:
        durasi_str = input("Durasi belajar (menit): ").strip()
        if not durasi_str:
            print("Durasi tidak boleh kosong. Silakan masukkan angka (contoh: 30).")
            continue
        try:
            durasi = int(durasi_str)
            if durasi <= 0:
                print("Durasi harus lebih dari 0 menit. Coba lagi.")
                continue
            break
        except ValueError:
            print("Masukkan angka bulat untuk durasi (contoh: 45). Coba lagi.")

    catatan_baru = {
        'mapel': mapel,
        'topik': topik,
        'durasi_menit': durasi,
        'tanggal': datetime.now().date().isoformat()
    }

    catatan.append(catatan_baru)
    simpan_data()
    print(f"✅ Catatan ditambahkan: {mapel} - {topik} ({durasi} menit) pada {catatan_baru['tanggal']}")

def lihat_catatan():
    """Tampilkan semua catatan dalam tabel rapi.

    Jika belum ada catatan, tampilkan pesan yang sesuai.
    """
    if not catatan:
        print("Belum ada catatan belajar.")
        return

    print("\nDaftar catatan belajar:")

    # Hitung lebar kolom secara dinamis berdasarkan isi
    no_w = max(2, len(str(len(catatan))))
    mapel_w = max(len("Mapel"), max((len(c['mapel']) for c in catatan), default=0))
    topik_w = max(len("Topik"), max((len(c['topik']) for c in catatan), default=0))
    durasi_list = [f"{c['durasi_menit']} menit" for c in catatan]
    durasi_w = max(len("Durasi"), max((len(s) for s in durasi_list), default=0))

    has_date = any('tanggal' in c for c in catatan)
    if has_date:
        tanggal_list = [c.get('tanggal', '-') for c in catatan]
        tanggal_w = max(len("Tanggal"), max((len(s) for s in tanggal_list), default=0))
        header = f"{'No':>{no_w}}  {'Mapel':<{mapel_w}}  {'Topik':<{topik_w}}  {'Durasi':>{durasi_w}}  {'Tanggal':<{tanggal_w}}"
    else:
        header = f"{'No':>{no_w}}  {'Mapel':<{mapel_w}}  {'Topik':<{topik_w}}  {'Durasi':>{durasi_w}}"

    print(header)
    print('-' * len(header))

    # Isi tabel
    for i, c in enumerate(catatan, start=1):
        mapel = c['mapel'] or '-'
        topik = c['topik'] or '-'
        durasi = f"{c['durasi_menit']} menit"
        if has_date:
            tanggal = c.get('tanggal', '-')
            print(f"{i:>{no_w}}  {mapel:<{mapel_w}}  {topik:<{topik_w}}  {durasi:>{durasi_w}}  {tanggal:<{tanggal_w}}")
        else:
            print(f"{i:>{no_w}}  {mapel:<{mapel_w}}  {topik:<{topik_w}}  {durasi:>{durasi_w}}")

    # Ringkasan
    print(f"\nTotal: {len(catatan)} catatan.")

def total_waktu():
    """Hitung total durasi belajar dari semua catatan (dalam menit) dan tampilkan ringkasan.

    Mengembalikan total menit sebagai int.
    """
    total = sum(int(c.get('durasi_menit', 0)) for c in catatan)
    jam = total // 60
    menit = total % 60

    if total == 0:
        print("Total waktu belajar: 0 menit")
    else:
        print(f"Total waktu belajar: {total} menit ({jam} jam {menit} menit)")

    return total


def ringkasan_mingguan():
    """Buat ringkasan waktu belajar dalam 7 hari terakhir (termasuk hari ini)."""
    if not catatan:
        print("Belum ada catatan belajar.")
        return

    today = datetime.now().date()
    week_start = today - timedelta(days=6)

    entries = []
    for c in catatan:
        t = c.get('tanggal')
        if not t:
            continue
        try:
            d = datetime.fromisoformat(t).date()
        except Exception:
            continue
        if week_start <= d <= today:
            entries.append((d, c))

    if not entries:
        print("Tidak ada catatan dalam 7 hari terakhir. (Catatan tanpa tanggal tidak dihitung)")
        return

    total = sum(c['durasi_menit'] for _, c in entries)
    jam = total // 60
    menit = total % 60

    print(f"\nRingkasan mingguan ({week_start.isoformat()} - {today.isoformat()}):")
    print(f"Total waktu belajar: {total} menit ({jam} jam {menit} menit)")

    per_mapel = {}
    for _, c in entries:
        per_mapel[c['mapel']] = per_mapel.get(c['mapel'], 0) + c['durasi_menit']

    sorted_mapel = sorted(per_mapel.items(), key=lambda x: x[1], reverse=True)
    print("\nPer mapel:")
    for m, t in sorted_mapel:
        pct = t * 100 / total if total else 0
        print(f"- {m}: {t} menit ({pct:.1f}%)")

    print("\nDetail catatan minggu ini:")
    entries.sort(key=lambda x: (x[0], x[1]['mapel']))
    for d, c in entries:
        print(f"- {d.isoformat()} | {c['mapel']} - {c['topik']} ({c['durasi_menit']} menit)")

    undated = sum(1 for c in catatan if 'tanggal' not in c)
    if undated:
        print(f"\nCatatan: {undated} catatan tanpa tanggal tidak dihitung (ditambahkan sebelum fitur ringkasan).")


def menu():
    print("\n=== Study Log App ===")
    print("1. Tambah catatan belajar")
    print("2. Lihat catatan belajar")
    print("3. Total waktu belajar")
    print("4. Ringkasan mingguan")
    print("5. Keluar")

# Muat data yang tersimpan (jika ada)
muat_data()

while True:
    menu()
    pilihan = input("Pilih menu: ")

    if pilihan == "1":
        tambah_catatan()
    elif pilihan == "2":
        lihat_catatan()
    elif pilihan == "3":
        total_waktu()
    elif pilihan == "4":
        ringkasan_mingguan()
    elif pilihan == "5":
        simpan_data()
        print("Data disimpan ke catatan.json. Terima kasih, terus semangat belajar!")
        break
    else:
        print("Pilihan tidak valid")