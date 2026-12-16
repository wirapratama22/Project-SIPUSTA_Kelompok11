"""Komponen UI yang dipakai ulang di banyak halaman."""
import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

AKSEN = "#6C5CE7"
HIJAU = "#00B894"
MERAH = "#D63031"
KUNING = "#FDCB6E"
BIRU = "#0984E3"


def warna_kartu():
    """Warna latar kartu untuk widget tk biasa (Canvas/ttk) yang tidak mengenal tuple light/dark."""
    return "#1C1F2B" if ctk.get_appearance_mode() == "Dark" else "#FFFFFF"


class KartuStatistik(ctk.CTkFrame):
    """Kartu angka ringkas di dashboard (Total Buku, Anggota, dst)."""

    def __init__(self, master, judul, warna=AKSEN):
        super().__init__(master, corner_radius=16, fg_color=("#FFFFFF", "#1C1F2B"))
        ctk.CTkFrame(self, width=6, height=46, corner_radius=3, fg_color=warna).pack(side="left", padx=(14, 10), pady=16)
        isi = ctk.CTkFrame(self, fg_color="transparent")
        isi.pack(side="left", pady=12)
        self._nilai = ctk.CTkLabel(isi, text="0", font=("Segoe UI", 28, "bold"))
        self._nilai.pack(anchor="w")
        ctk.CTkLabel(isi, text=judul, font=("Segoe UI", 12), text_color=("#6B7280", "#9CA3AF")).pack(anchor="w")

    def set(self, nilai):
        self._nilai.configure(text=str(nilai))


class KubuWidget(ctk.CTkFrame):
    """Kartu berisi maskot Kubu + gelembung dialog. Panggil tampilkan(maskot)."""

    def __init__(self, master, lebar=190, tinggi=130):
        super().__init__(master, corner_radius=16, fg_color=("#FFFFFF", "#1C1F2B"))
        self._canvas = tk.Canvas(self, width=lebar, height=tinggi, highlightthickness=0, bd=0)
        self._canvas.pack(padx=12, pady=(12, 0))
        self._nama = ctk.CTkLabel(self, text="Kubu", font=("Segoe UI", 13, "bold"), text_color=AKSEN)
        self._nama.pack()
        self._dialog = ctk.CTkLabel(self, text="", wraplength=lebar, justify="center", font=("Segoe UI", 12))
        self._dialog.pack(padx=12, pady=(2, 14))

    def tampilkan(self, maskot):
        self._canvas.configure(bg=warna_kartu())
        maskot.gambar(self._canvas)
        self._dialog.configure(text=maskot.pesan)


def buat_tabel(master, kolom, tinggi=10):
    """kolom: list (id, judul, lebar). Mengembalikan ttk.Treeview yang sudah di-style sesuai mode."""
    gelap = ctk.get_appearance_mode() == "Dark"
    bg, fg = ("#1C1F2B", "#E5E7EB") if gelap else ("#FFFFFF", "#111827")
    gaya = ttk.Style()
    gaya.theme_use("clam")
    gaya.configure("Sipusta.Treeview", background=bg, fieldbackground=bg, foreground=fg,
                   rowheight=32, borderwidth=0, font=("Segoe UI", 10))
    gaya.configure("Sipusta.Treeview.Heading", background=AKSEN, foreground="white",
                   relief="flat", font=("Segoe UI", 10, "bold"))
    gaya.map("Sipusta.Treeview", background=[("selected", AKSEN)], foreground=[("selected", "white")])
    tabel = ttk.Treeview(master, columns=[k[0] for k in kolom], show="headings",
                         style="Sipusta.Treeview", height=tinggi, selectmode="browse")
    for kid, judul, lebar in kolom:
        tabel.heading(kid, text=judul)
        tabel.column(kid, width=lebar, anchor="w")
    tabel.tag_configure("telat", foreground="#FF7675")
    tabel.tag_configure("selesai", foreground="#00B894")
    return tabel


def isi_tabel(tabel, baris):
    """baris: list (iid, nilai_tuple, tag_atau_None)."""
    tabel.delete(*tabel.get_children())
    for iid, nilai, tag in baris:
        tabel.insert("", "end", iid=str(iid), values=nilai, tags=(tag,) if tag else ())
