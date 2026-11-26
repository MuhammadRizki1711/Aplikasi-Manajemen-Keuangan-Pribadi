import json
import os
import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

# ---------------------------------------------------------------------------
# STRUKTUR DATA
# ---------------------------------------------------------------------------

# <<< TUPLE
# Tuple digunakan untuk menyimpan jenis transaksi yang nilainya tetap
JENIS_TRANSAKSI = ("Pemasukan", "Pengeluaran")


# <<< DICTIONARY + LIST
# Dictionary digunakan untuk menghubungkan jenis transaksi dengan kategorinya.
# Value di dalam dictionary berupa LIST.
KATEGORI = {
    "Pemasukan": [
        "Uang Saku",
        "Gaji",
        "Beasiswa",
        "Lainnya"
    ],
    "Pengeluaran": [
        "Makan",
        "Transportasi",
        "Belanja",
        "Pendidikan",
        "Hiburan",
        "Lainnya"
    ],
}


FILE_DATA = "data_keuangan.json"


# <<< LIST
# List digunakan untuk menyimpan semua transaksi.
daftar_transaksi = []

# ---------------------------------------------------------------------------
# FUNGSI LOGIKA
# ---------------------------------------------------------------------------

def validasi_jumlah(teks):
    """Mengubah teks jadi angka dan memastikan nilainya valid (> 0)."""
    
    teks = teks.strip().replace(".", "").replace(",", "")
    
    if teks == "":
        raise ValueError("Jumlah tidak boleh kosong.")
    
    try:
        jumlah = int(teks)
    except ValueError:
        raise ValueError("Jumlah harus berupa angka (contoh: 50000).")
    
    if jumlah <= 0:
        raise ValueError("Jumlah harus lebih besar dari 0.")
    
    return jumlah


def hitung_total(daftar, jenis):
    """Menghitung total semua transaksi dengan jenis tertentu."""

    # <<< LIST
    # 'daftar' merupakan list yang berisi banyak transaksi.
    
    return sum(
        t["jumlah"]
        for t in daftar
        if t["jenis"] == jenis
    )


def hitung_saldo(daftar):
    """Saldo = total pemasukan - total pengeluaran."""

    return (
        hitung_total(daftar, "Pemasukan")
        - hitung_total(daftar, "Pengeluaran")
    )


def hitung_per_kategori(daftar, jenis="Pengeluaran"):
    """Mengembalikan dictionary {kategori: total} untuk jenis tertentu."""

    # <<< DICTIONARY
    # Dictionary untuk menyimpan total berdasarkan kategori.
    hasil = {}

    for t in daftar:
        if t["jenis"] == jenis:
            
            hasil[t["kategori"]] = (
                hasil.get(t["kategori"], 0)
                + t["jumlah"]
            )

    return hasil


def tambah_transaksi(
    daftar,
    jenis,
    kategori,
    jumlah,
    keterangan=""
):
    """Menambah transaksi baru ke daftar dan mengembalikan transaksi tsb."""

    if jenis not in JENIS_TRANSAKSI:
        raise ValueError("Jenis transaksi tidak valid.")

    if kategori not in KATEGORI[jenis]:
        raise ValueError("Pilih kategori terlebih dahulu.")

    # Pengeluaran tidak boleh melebihi saldo yang ada
    if jenis == "Pengeluaran" and jumlah > hitung_saldo(daftar):
        raise ValueError("Saldo tidak cukup untuk pengeluaran ini.")

    id_baru = max(
        (t["id"] for t in daftar),
        default=0
    ) + 1


    # <<< DICTIONARY
    # Dictionary digunakan untuk menyimpan SATU transaksi.
    transaksi = {
        "id": id_baru,
        "tanggal": date.today().isoformat(),
        "jenis": jenis,
        "kategori": kategori,
        "jumlah": jumlah,
        "keterangan": keterangan.strip(),
    }


    # <<< LIST
    # Transaksi dictionary dimasukkan ke dalam list daftar_transaksi.
    daftar.append(transaksi)

    return transaksi


def ubah_transaksi(
    daftar,
    id_transaksi,
    kategori,
    jumlah,
    keterangan
):
    """Mengubah kategori, jumlah, dan keterangan transaksi berdasarkan id."""

    # <<< LIST
    # 'daftar' merupakan list yang berisi transaksi.
    for t in daftar:

        # <<< DICTIONARY
        # 't' adalah satu dictionary transaksi.
        if t["id"] == id_transaksi:

            if kategori not in KATEGORI[t["jenis"]]:
                raise ValueError(
                    "Kategori tidak sesuai dengan jenis transaksi."
                )

            # Cek saldo
            selisih = jumlah - t["jumlah"]

            if (
                t["jenis"] == "Pengeluaran"
                and selisih > hitung_saldo(daftar)
            ):
                raise ValueError(
                    "Saldo tidak cukup untuk perubahan ini."
                )

            if (
                t["jenis"] == "Pemasukan"
                and -selisih > hitung_saldo(daftar)
            ):
                raise ValueError(
                    "Perubahan membuat saldo menjadi minus."
                )

            t["kategori"] = kategori
            t["jumlah"] = jumlah
            t["keterangan"] = keterangan.strip()

            return t

    raise ValueError("Transaksi tidak ditemukan.")


def hapus_transaksi(daftar, id_transaksi):
    """Menghapus transaksi berdasarkan id."""

    # <<< LIST
    for t in daftar:

        # <<< DICTIONARY
        if t["id"] == id_transaksi:

            # Menghapus pemasukan tidak boleh membuat saldo minus
            if (
                t["jenis"] == "Pemasukan"
                and t["jumlah"] > hitung_saldo(daftar)
            ):
                raise ValueError(
                    "Tidak bisa dihapus: saldo akan menjadi minus."
                )

            # <<< LIST
            # Menghapus dictionary transaksi dari list.
            daftar.remove(t)

            return

    raise ValueError("Transaksi tidak ditemukan.")


def simpan_ke_file(
    daftar,
    nama_file=FILE_DATA
):
    """Menyimpan data ke file JSON agar tidak hilang saat program ditutup."""

    try:
        with open(
            nama_file,
            "w",
            encoding="utf-8"
        ) as f:

            # <<< LIST
            # daftar berisi kumpulan dictionary transaksi.
            json.dump(
                daftar,
                f,
                indent=2,
                ensure_ascii=False
            )

    except OSError as e:
        raise ValueError(
            f"Gagal menyimpan data: {e}"
        )


def muat_dari_file(
    nama_file=FILE_DATA
):
    """Memuat data dari file JSON. Jika file belum ada/rusak -> list kosong."""

    if not os.path.exists(nama_file):
        return []

    try:
        with open(
            nama_file,
            "r",
            encoding="utf-8"
        ) as f:

            # <<< LIST
            # Data JSON yang dimuat berupa list transaksi.
            return json.load(f)

    except (
        json.JSONDecodeError,
        OSError
    ):
        return []


def format_rupiah(angka):
    """Contoh: 1500000 -> 'Rp 1.500.000'."""

    teks = f"{abs(angka):,}".replace(",", ".")

    return (
        f"-Rp {teks}"
        if angka < 0
        else f"Rp {teks}"
    )


# ---------------------------------------------------------------------------
# GUI TKINTER
# ---------------------------------------------------------------------------

class AplikasiKeuangan(tk.Tk):

    def __init__(self):
        super().__init__()

        self.title(
            "Manajemen Keuangan Pribadi"
        )

        self.geometry(
            "860x600"
        )

        self.minsize(
            780,
            540
        )

        self.id_terpilih = None

        self.buat_ringkasan()
        self.buat_form()
        self.buat_tabel()
        self.buat_laporan_kategori()
        self.refresh_tampilan()


    # -----------------------------------------------------------------------
    # BAGIAN RINGKASAN
    # -----------------------------------------------------------------------

    def buat_ringkasan(self):

        frame = tk.Frame(
            self,
            pady=8
        )

        frame.pack(
            fill="x",
            padx=12
        )

        self.lbl_masuk = tk.Label(
            frame,
            font=("Segoe UI", 11, "bold"),
            fg="#1b7f3b"
        )

        self.lbl_keluar = tk.Label(
            frame,
            font=("Segoe UI", 11, "bold"),
            fg="#c0392b"
        )

        self.lbl_saldo = tk.Label(
            frame,
            font=("Segoe UI", 13, "bold")
        )

        self.lbl_masuk.pack(
            side="left",
            expand=True
        )

        self.lbl_keluar.pack(
            side="left",
            expand=True
        )

        self.lbl_saldo.pack(
            side="left",
            expand=True
        )


    # -----------------------------------------------------------------------
    # FORM TRANSAKSI
    # -----------------------------------------------------------------------

    def buat_form(self):

        frame = ttk.LabelFrame(
            self,
            text="Input Transaksi"
        )

        frame.pack(
            fill="x",
            padx=12,
            pady=4
        )


        ttk.Label(
            frame,
            text="Jenis"
        ).grid(
            row=0,
            column=0,
            padx=6,
            pady=6,
            sticky="w"
        )


        self.var_jenis = tk.StringVar(
            value=JENIS_TRANSAKSI[0]
        )


        cb_jenis = ttk.Combobox(
            frame,
            textvariable=self.var_jenis,
            values=JENIS_TRANSAKSI,
            state="readonly",
            width=14
        )


        cb_jenis.grid(
            row=0,
            column=1,
            padx=6
        )


        cb_jenis.bind(
            "<<ComboboxSelected>>",
            self.ganti_jenis
        )


        ttk.Label(
            frame,
            text="Kategori"
        ).grid(
            row=0,
            column=2,
            padx=6,
            sticky="w"
        )


        self.var_kategori = tk.StringVar()


        self.cb_kategori = ttk.Combobox(
            frame,
            textvariable=self.var_kategori,
            state="readonly",
            width=16
        )


        self.cb_kategori.grid(
            row=0,
            column=3,
            padx=6
        )


        ttk.Label(
            frame,
            text="Jumlah (Rp)"
        ).grid(
            row=1,
            column=0,
            padx=6,
            pady=6,
            sticky="w"
        )


        self.var_jumlah = tk.StringVar()


        ttk.Entry(
            frame,
            textvariable=self.var_jumlah,
            width=17
        ).grid(
            row=1,
            column=1,
            padx=6
        )


        ttk.Label(
            frame,
            text="Keterangan"
        ).grid(
            row=1,
            column=2,
            padx=6,
            sticky="w"
        )


        self.var_ket = tk.StringVar()


        ttk.Entry(
            frame,
            textvariable=self.var_ket,
            width=34
        ).grid(
            row=1,
            column=3,
            columnspan=2,
            padx=6,
            sticky="w"
        )


        tombol = ttk.Frame(frame)

        tombol.grid(
            row=2,
            column=0,
            columnspan=5,
            pady=8
        )


        ttk.Button(
            tombol,
            text="Tambah",
            command=self.aksi_tambah
        ).pack(
            side="left",
            padx=4
        )


        ttk.Button(
            tombol,
            text="Simpan Perubahan",
            command=self.aksi_ubah
        ).pack(
            side="left",
            padx=4
        )


        ttk.Button(
            tombol,
            text="Hapus",
            command=self.aksi_hapus
        ).pack(
            side="left",
            padx=4
        )


        ttk.Button(
            tombol,
            text="Bersihkan Form",
            command=self.bersihkan_form
        ).pack(
            side="left",
            padx=4
        )


        self.ganti_jenis()


    # -----------------------------------------------------------------------
    # TABEL
    # -----------------------------------------------------------------------

    def buat_tabel(self):

        frame = ttk.LabelFrame(
            self,
            text="Riwayat Transaksi (klik baris untuk mengubah/menghapus)"
        )

        frame.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=4
        )


        # <<< TUPLE
        # Tuple digunakan untuk menyimpan nama-nama kolom tabel.
        kolom = (
            "id",
            "tanggal",
            "jenis",
            "kategori",
            "jumlah",
            "keterangan"
        )


        self.tabel = ttk.Treeview(
            frame,
            columns=kolom,
            show="headings",
            height=8
        )


        # <<< DICTIONARY
        # Dictionary digunakan untuk menentukan lebar setiap kolom.
        lebar = {
            "id": 40,
            "tanggal": 90,
            "jenis": 90,
            "kategori": 110,
            "jumlah": 110,
            "keterangan": 280
        }


        for k in kolom:

            self.tabel.heading(
                k,
                text=k.capitalize()
            )

            self.tabel.column(
                k,
                width=lebar[k],
                anchor="w"
            )


        self.tabel.pack(
            side="left",
            fill="both",
            expand=True
        )


        scroll = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=self.tabel.yview
        )


        scroll.pack(
            side="right",
            fill="y"
        )


        self.tabel.configure(
            yscrollcommand=scroll.set
        )


        self.tabel.bind(
            "<<TreeviewSelect>>",
            self.pilih_baris
        )


    # -----------------------------------------------------------------------
    # LAPORAN KATEGORI
    # -----------------------------------------------------------------------

    def buat_laporan_kategori(self):

        frame = ttk.LabelFrame(
            self,
            text="Total Pengeluaran per Kategori"
        )

        frame.pack(
            fill="x",
            padx=12,
            pady=(4, 10)
        )


        self.lbl_kategori = tk.Label(
            frame,
            justify="left",
            anchor="w"
        )


        self.lbl_kategori.pack(
            fill="x",
            padx=8,
            pady=4
        )


    # -----------------------------------------------------------------------
    # AKSI TOMBOL
    # -----------------------------------------------------------------------

    def ganti_jenis(self, _event=None):

        # <<< LIST
        # daftar_kat berisi list kategori sesuai jenis transaksi.
        daftar_kat = KATEGORI[
            self.var_jenis.get()
        ]


        self.cb_kategori["values"] = daftar_kat

        self.var_kategori.set(
            daftar_kat[0]
        )


    def aksi_tambah(self):

        try:

            jumlah = validasi_jumlah(
                self.var_jumlah.get()
            )


            tambah_transaksi(
                daftar_transaksi,
                self.var_jenis.get(),
                self.var_kategori.get(),
                jumlah,
                self.var_ket.get()
            )


            simpan_ke_file(
                daftar_transaksi
            )


        except ValueError as e:

            messagebox.showerror(
                "Input tidak valid",
                str(e)
            )

            return


        self.bersihkan_form()
        self.refresh_tampilan()


    def aksi_ubah(self):

        if self.id_terpilih is None:

            messagebox.showwarning(
                "Belum memilih",
                "Pilih transaksi di tabel terlebih dahulu."
            )

            return


        try:

            jumlah = validasi_jumlah(
                self.var_jumlah.get()
            )


            ubah_transaksi(
                daftar_transaksi,
                self.id_terpilih,
                self.var_kategori.get(),
                jumlah,
                self.var_ket.get()
            )


            simpan_ke_file(
                daftar_transaksi
            )


        except ValueError as e:

            messagebox.showerror(
                "Gagal mengubah",
                str(e)
            )

            return


        self.bersihkan_form()
        self.refresh_tampilan()


    def aksi_hapus(self):

        if self.id_terpilih is None:

            messagebox.showwarning(
                "Belum memilih",
                "Pilih transaksi di tabel terlebih dahulu."
            )

            return


        if not messagebox.askyesno(
            "Konfirmasi",
            "Yakin ingin menghapus transaksi ini?"
        ):
            return


        try:

            hapus_transaksi(
                daftar_transaksi,
                self.id_terpilih
            )


            simpan_ke_file(
                daftar_transaksi
            )


        except ValueError as e:

            messagebox.showerror(
                "Gagal menghapus",
                str(e)
            )

            return


        self.bersihkan_form()
        self.refresh_tampilan()


    def pilih_baris(self, _event=None):

        terpilih = self.tabel.selection()

        if not terpilih:
            return


        nilai = self.tabel.item(
            terpilih[0],
            "values"
        )


        self.id_terpilih = int(
            nilai[0]
        )


        self.var_jenis.set(
            nilai[2]
        )


        self.ganti_jenis()


        self.var_kategori.set(
            nilai[3]
        )


        self.var_jumlah.set(
            nilai[4]
            .replace("Rp ", "")
            .replace(".", "")
        )


        self.var_ket.set(
            nilai[5]
        )


    def bersihkan_form(self):

        self.id_terpilih = None

        self.var_jumlah.set("")

        self.var_ket.set("")

        self.ganti_jenis()

        self.tabel.selection_remove(
            self.tabel.selection()
        )


    # -----------------------------------------------------------------------
    # REFRESH TAMPILAN
    # -----------------------------------------------------------------------

    def refresh_tampilan(self):

        # <<< LIST
        # Mengambil semua data dari list transaksi.
        for baris in self.tabel.get_children():

            self.tabel.delete(
                baris
            )


        # <<< LIST + DICTIONARY
        # daftar_transaksi = LIST
        # t = DICTIONARY satu transaksi
        for t in reversed(daftar_transaksi):

            self.tabel.insert(
                "",
                "end",
                values=(
                    t["id"],
                    t["tanggal"],
                    t["jenis"],
                    t["kategori"],
                    format_rupiah(t["jumlah"]),
                    t["keterangan"]
                )
            )


        masuk = hitung_total(
            daftar_transaksi,
            "Pemasukan"
        )


        keluar = hitung_total(
            daftar_transaksi,
            "Pengeluaran"
        )


        saldo = hitung_saldo(
            daftar_transaksi
        )


        self.lbl_masuk.config(
            text=f"Pemasukan: {format_rupiah(masuk)}"
        )


        self.lbl_keluar.config(
            text=f"Pengeluaran: {format_rupiah(keluar)}"
        )


        self.lbl_saldo.config(
            text=f"Saldo: {format_rupiah(saldo)}",
            fg="#1b7f3b"
            if saldo >= 0
            else "#c0392b"
        )


        # <<< DICTIONARY
        # per_kat berisi kategori dan total pengeluarannya.
        per_kat = hitung_per_kategori(
            daftar_transaksi
        )


        if per_kat:

            teks = "   |   ".join(
                f"{k}: {format_rupiah(v)}"
                for k, v in per_kat.items()
            )

        else:

            teks = "Belum ada pengeluaran."

        self.lbl_kategori.config(
            text=teks,
            wraplength=800
        )
# ---------------------------------------------------------------------------
# PROGRAM UTAMA
# ---------------------------------------------------------------------------

if __name__ == "__main__":

    # <<< LIST
    # Data dari file dimasukkan ke list daftar_transaksi.
    daftar_transaksi.extend(
        muat_dari_file()
    )

    AplikasiKeuangan().mainloop()