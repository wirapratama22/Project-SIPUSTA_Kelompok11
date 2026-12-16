import customtkinter as ctk

from models.maskot import KubuSenang
from services.perpustakaan_service import SipustaError
from ui.widgets import AKSEN, KubuWidget


class LoginView(ctk.CTkFrame):
    def __init__(self, master, service, saat_berhasil):
        super().__init__(master, fg_color=("#F4F6FB", "#12141C"))
        self._service, self._saat_berhasil = service, saat_berhasil

        kartu = ctk.CTkFrame(self, corner_radius=24, fg_color=("#FFFFFF", "#1C1F2B"), width=380)
        kartu.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(kartu, text="📚 SIPUSTA", font=("Segoe UI", 30, "bold"), text_color=AKSEN).pack(padx=50, pady=(28, 0))
        ctk.CTkLabel(kartu, text="Sistem Informasi Perpustakaan", font=("Segoe UI", 12),
                     text_color=("#6B7280", "#9CA3AF")).pack()

        kubu = KubuWidget(kartu)
        kubu.pack(pady=10)
        kubu.tampilkan(KubuSenang("Halo! Aku Kubu. Yuk masuk dulu."))

        self._user = ctk.CTkEntry(kartu, placeholder_text="Username", width=280, height=40, corner_radius=12)
        self._user.pack(pady=(4, 8))
        self._pass = ctk.CTkEntry(kartu, placeholder_text="Password", show="•", width=280, height=40, corner_radius=12)
        self._pass.pack(pady=4)
        self._pesan = ctk.CTkLabel(kartu, text="", text_color="#FF7675", font=("Segoe UI", 12))
        self._pesan.pack(pady=(6, 0))
        ctk.CTkButton(kartu, text="Masuk", width=280, height=42, corner_radius=12, fg_color=AKSEN,
                      font=("Segoe UI", 14, "bold"), command=self._masuk).pack(pady=(8, 6))
        ctk.CTkLabel(kartu, text="Demo: admin / admin123  •  budi / budi123", font=("Segoe UI", 11),
                     text_color=("#9CA3AF", "#6B7280")).pack(pady=(0, 24))

        self._user.bind("<Return>", lambda e: self._masuk())
        self._pass.bind("<Return>", lambda e: self._masuk())
        self._user.focus()

    def _masuk(self):
        try:
            pengguna = self._service.login(self._user.get(), self._pass.get())
        except SipustaError as e:
            self._pesan.configure(text=str(e))
            return
        self._saat_berhasil(pengguna)
