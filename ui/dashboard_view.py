import customtkinter as ctk
import os

from tkinter import filedialog, messagebox
from services.laporan_service import LaporanExcel
from models.maskot import pilih_maskot
from ui.base_view import BaseView
from ui.widgets import AKSEN, BIRU, HIJAU, MERAH, KUNING, KartuStatistik, KubuWidget, buat_tabel, isi_tabel, warna_kartu
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import date


class DashboardView(BaseView):
    JUDUL = "Dashboard"

    def bangun(self):
        for k in range(4):
            self.grid_columnconfigure(k, weight=1, uniform="k")
        self.grid_rowconfigure(2, weight=1)
        self.judul_halaman(f"Halo, {self.pengguna.nama} 👋")

        self._kartu = {}
        for i, (kunci, judul, warna) in enumerate([("total_buku", "Total Buku", AKSEN), ("anggota", "Anggota", BIRU),
                                                   ("dipinjam", "Sedang Dipinjam", HIJAU), ("terlambat", "Terlambat", MERAH)]):
            kartu = KartuStatistik(self, judul, warna)
            kartu.grid(row=1, column=i, sticky="ew", padx=6, pady=(0, 12))
            self._kartu[kunci] = kartu

        self._kubu = KubuWidget(self)
        self._kubu.grid(row=2, column=0, sticky="n", padx=6)

        tab = ctk.CTkTabview(self, corner_radius=16, fg_color=("#FFFFFF", "#1C1F2B"))
        tab.grid(row=2, column=1, columnspan=3, sticky="nsew", padx=6)
        t_transaksi = tab.add("Transaksi Terbaru")
        t_peringkat = tab.add("🏆 Leaderboard")
        t_grafik = tab.add("📊 Statistik")

        self._tabel = buat_tabel(t_transaksi, [("anggota", "Anggota", 140), ("judul", "Judul Buku", 230),
                                               ("tgl", "Tanggal", 100), ("status", "Status", 100)], tinggi=9)
        self._tabel.pack(fill="both", expand=True, padx=6, pady=6)

        self._tabel_rank = buat_tabel(t_peringkat, [("rank", "Peringkat", 80), ("nama", "Anggota", 180),
                                                    ("level", "Level", 170), ("xp", "XP", 80)], tinggi=9)
        self._tabel_rank.pack(fill="both", expand=True, padx=6, pady=6)

        self._fig = Figure(figsize=(7, 3.4), dpi=100)
        self._kanvas = FigureCanvasTkAgg(self._fig, master=t_grafik)
        self._kanvas.get_tk_widget().pack(fill="both", expand=True, padx=6, pady=6)
        
        if "lihat_semua_riwayat" in self.pengguna.hak_akses():
            ctk.CTkButton(self, text="📥 Unduh Laporan (Excel)", height=38, fg_color=AKSEN,
                          command=self._unduh_laporan).grid(row=3, column=3, sticky="e", padx=6, pady=(10, 0))

    def muat_ulang(self):
        stat = self.service.statistik()
        for kunci, kartu in self._kartu.items():
            kartu.set(stat[kunci])
        self._kubu.tampilkan(pilih_maskot(stat, self.pengguna.nama.split()[0]))   # ekspresi Kubu mengikuti kondisi
        id_anggota = None if "lihat_semua_riwayat" in self.pengguna.hak_akses() else self.pengguna.id
        baris = [(r["id"], (r["anggota"], r["judul"], r["tgl_pinjam"].strftime("%d-%m-%Y"), r["status"].capitalize()),
                  "selesai" if r["status"] == "dikembalikan" else None)
                 for r in self.service.riwayat(8, id_anggota)]
        isi_tabel(self._tabel, baris)
        medali = {1: "🥇 1", 2: "🥈 2", 3: "🥉 3"}
        isi_tabel(self._tabel_rank, [
            (r["id"], (medali.get(r["peringkat"], f"   {r['peringkat']}"), r["nama"], r["level"], r["xp"]),
             "selesai" if r["id"] == self.pengguna.id else None)     # baris milik sendiri diberi warna hijau
            for r in self.service.leaderboard(10)])
        self._gambar_grafik()

    def _gambar_grafik(self):
        d = self.service.statistik_grafik()
        gelap = ctk.get_appearance_mode() == "Dark"
        bg, fg = warna_kartu(), ("#E5E7EB" if gelap else "#111827")
        self._fig.clear()
        self._fig.patch.set_facecolor(bg)

        def siapkan(posisi, judul):
            ax = self._fig.add_subplot(1, 3, posisi)
            ax.set_facecolor(bg)
            ax.set_title(judul, color=fg, fontsize=10, fontweight="bold")
            ax.tick_params(colors=fg, labelsize=8)
            for sisi in ("top", "right"):
                ax.spines[sisi].set_visible(False)
            for sisi in ("left", "bottom"):
                ax.spines[sisi].set_color(fg)
            return ax

        # 1) buku terpopuler
        ax1 = siapkan(1, "Buku Terpopuler")
        if d["populer"]:
            label = [(j[:14] + "…") if len(j) > 14 else j for j, _ in d["populer"]]
            ax1.barh(label[::-1], [n for _, n in d["populer"]][::-1], color=AKSEN)
            ax1.xaxis.get_major_locator().set_params(integer=True)
        else:
            ax1.text(0.5, 0.5, "Belum ada data", ha="center", color=fg, transform=ax1.transAxes)

        # 2) peminjaman per bulan
        ax2 = siapkan(2, "Peminjaman / Bulan")
        ax2.bar([b for b, _ in d["per_bulan"]], [n for _, n in d["per_bulan"]], color=BIRU)
        ax2.yaxis.get_major_locator().set_params(integer=True)

        # 3) total denda
        ax3 = siapkan(3, "Total Denda (Rp)")
        ax3.bar(["Lunas", "Belum"], [d["denda"]["lunas"], d["denda"]["belum"]], color=[HIJAU, MERAH])
        for i, v in enumerate((d["denda"]["lunas"], d["denda"]["belum"])):
            ax3.text(i, v, f"{v:,}".replace(",", "."), ha="center", va="bottom", color=fg, fontsize=8)

        self._fig.tight_layout()
        self._kanvas.draw_idle()

    def _unduh_laporan(self):
        path = filedialog.asksaveasfilename(
            parent=self, defaultextension=".xlsx", filetypes=[("Excel", "*.xlsx")],
            initialfile=f"laporan_sipusta_{date.today().isoformat()}.xlsx")
        if not path:
            return
        try:
            LaporanExcel(self.service).simpan(path)
        except PermissionError:
            messagebox.showerror("Gagal", "File sedang dibuka di Excel. Tutup dulu lalu coba lagi.")
            return
        if messagebox.askyesno("Laporan tersimpan", "Laporan berhasil dibuat. Buka sekarang?"):
            os.startfile(path)        # Windows