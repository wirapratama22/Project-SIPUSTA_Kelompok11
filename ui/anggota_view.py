import customtkinter as ctk

from services.perpustakaan_service import SipustaError
from ui.base_view import BaseView
from ui.widgets import AKSEN, buat_tabel, isi_tabel


class AnggotaView(BaseView):
    JUDUL = "Anggota"

    def bangun(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.judul_halaman("Anggota")

        # tabel daftar anggota
        panel = ctk.CTkFrame(self, corner_radius=16, fg_color=("#FFFFFF", "#1C1F2B"))
        panel.grid(row=1, column=0, sticky="nsew")
        self._tabel = buat_tabel(
            panel,
            [("nama", "Nama", 200), ("username", "Username", 160), ("xp", "XP", 80)],
            tinggi=14,
        )
        self._tabel.pack(fill="both", expand=True, padx=12, pady=12)

        # form pendaftaran
        form = ctk.CTkFrame(self, corner_radius=16, fg_color=("#FFFFFF", "#1C1F2B"))
        form.grid(row=1, column=1, sticky="ns", padx=(12, 0))
        ctk.CTkLabel(form, text="Daftarkan Anggota",
                     font=("Segoe UI", 15, "bold")).pack(padx=14, pady=(14, 6), anchor="w")

        self._isian = {}
        for kunci, label, rahasia in [("nama", "Nama lengkap", False),
                                      ("username", "Username", False),
                                      ("password", "Password", True)]:
            e = ctk.CTkEntry(form, placeholder_text=label, width=200, height=34,
                             show="*" if rahasia else "")
            e.pack(padx=16, pady=4)
            self._isian[kunci] = e

        self._status = ctk.CTkLabel(form, text="", wraplength=200, font=("Segoe UI", 11))
        self._status.pack(padx=16)
        ctk.CTkButton(form, text="Simpan", fg_color=AKSEN,
                      command=self._simpan).pack(padx=16, pady=(6, 16), fill="x")

    def _simpan(self):
        try:
            self.service.daftarkan_anggota(
                self._isian["username"].get(),
                self._isian["password"].get(),
                self._isian["nama"].get(),
            )
        except SipustaError as e:
            self._status.configure(text=str(e), text_color="#FF7675")
            return
        for e in self._isian.values():
            e.delete(0, "end")
        self._status.configure(text="Anggota terdaftar ✓", text_color="#00B894")
        self.muat_ulang()

    def muat_ulang(self):
        anggota = self.service.daftar_anggota()
        isi_tabel(
            self._tabel,
            [(a.id, (a.nama, getattr(a, "username", "-"), a.xp), None) for a in anggota],
        )