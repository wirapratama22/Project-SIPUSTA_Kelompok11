"""Ekspor laporan perpustakaan ke Excel (.xlsx). Hanya membaca data lewat service, tidak mengubah database."""
from datetime import date

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

UNGU = "6C5CE7"


class LaporanExcel:
    def __init__(self, service):
        self._service = service

    def simpan(self, path):
        wb = Workbook()
        self._sheet_ringkasan(wb.active)
        self._sheet_riwayat(wb.create_sheet("Riwayat"))
        self._sheet_leaderboard(wb.create_sheet("Leaderboard"))
        self._sheet_statistik(wb.create_sheet("Statistik"))
        wb.save(path)
        return path

    # ------------------------------------------------------------- helper tampilan
    @staticmethod
    def _header(ws, baris, kolom):
        for i, judul in enumerate(kolom, start=1):
            c = ws.cell(row=baris, column=i, value=judul)
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor=UNGU)
            c.alignment = Alignment(horizontal="center")

    @staticmethod
    def _lebar(ws):
        for kolom in ws.columns:
            panjang = max(len(str(c.value)) if c.value is not None else 0 for c in kolom)
            ws.column_dimensions[get_column_letter(kolom[0].column)].width = min(max(panjang + 3, 12), 45)

    @staticmethod
    def _tgl(t):
        return t.strftime("%d-%m-%Y") if t else "-"

    # ------------------------------------------------------------- sheet
    def _sheet_ringkasan(self, ws):
        ws.title = "Ringkasan"
        stat = self._service.statistik()
        denda = self._service.statistik_grafik()["denda"]
        ws["A1"] = "Laporan Perpustakaan SIPUSTA"
        ws["A1"].font = Font(bold=True, size=14)
        ws["A2"] = f"Dibuat pada {date.today().strftime('%d-%m-%Y')}"
        self._header(ws, 4, ["Keterangan", "Nilai"])
        for i, (k, v) in enumerate([
            ("Total buku", stat["total_buku"]), ("Jumlah anggota", stat["anggota"]),
            ("Sedang dipinjam", stat["dipinjam"]), ("Terlambat", stat["terlambat"]),
            ("Stok menipis", stat["stok_menipis"]),
            ("Denda lunas (Rp)", denda["lunas"]), ("Denda belum dibayar (Rp)", denda["belum"]),
        ], start=5):
            ws.cell(row=i, column=1, value=k)
            ws.cell(row=i, column=2, value=v)
        self._lebar(ws)

    def _sheet_riwayat(self, ws):
        self._header(ws, 1, ["ID", "Anggota", "Judul Buku", "Tgl Pinjam", "Jatuh Tempo", "Tgl Kembali", "Status"])
        for r in self._service.riwayat(100000):
            ws.append([r["id"], r["anggota"], r["judul"], self._tgl(r["tgl_pinjam"]),
                       self._tgl(r["tgl_jatuh_tempo"]), self._tgl(r["tgl_kembali"]), r["status"].capitalize()])
        ws.freeze_panes = "A2"
        self._lebar(ws)

    def _sheet_leaderboard(self, ws):
        self._header(ws, 1, ["Peringkat", "Anggota", "Level", "XP"])
        for r in self._service.leaderboard(100):
            ws.append([r["peringkat"], r["nama"], r["level"], r["xp"]])
        self._lebar(ws)

    def _sheet_statistik(self, ws):
        d = self._service.statistik_grafik()
        self._header(ws, 1, ["Buku Terpopuler", "Jumlah Dipinjam"])
        for judul, n in d["populer"]:
            ws.append([judul, n])
        ws.append([])
        baris = ws.max_row + 1
        self._header(ws, baris, ["Bulan", "Jumlah Peminjaman"])
        for bulan, n in d["per_bulan"]:
            ws.append([bulan, n])
        self._lebar(ws)