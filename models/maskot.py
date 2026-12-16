"""Maskot 'Kubu' si Kutu Buku. Kelas induk menggambar tubuh (TEMPLATE METHOD), setiap kelas turunan
meng-override _wajah() untuk ekspresi berbeda (POLYMORPHISM). Digambar langsung dengan Canvas,
jadi tidak butuh file gambar; nanti boleh diganti ilustrasi sendiri di folder assets/."""
from abc import ABC, abstractmethod

HIJAU = "#7BC96F"
HIJAU_TUA = "#4FA34A"
TINTA = "#2D3436"
KACAMATA = "#8D6E63"


class Maskot(ABC):
    NAMA = "Kubu"
    PESAN_DEFAULT = ""
    LOMPAT = 0                      # pergeseran vertikal (untuk animasi lompat)

    def __init__(self, pesan=None):
        self._pesan = pesan or self.PESAN_DEFAULT

    @property
    def pesan(self):
        return self._pesan

    def gambar(self, c, ox=10, oy=36):
        """Template method: tubuh + kacamata sama untuk semua, wajah diserahkan ke subclass."""
        c.delete("all")
        oy += self.LOMPAT
        for i in range(3):                                   # badan ulat
            x = ox + i * 26
            c.create_oval(x, oy + 22, x + 40, oy + 60, fill=HIJAU_TUA, outline="")
        hx, hy = ox + 80, oy                                 # kepala
        c.create_line(hx + 18, hy + 2, hx + 10, hy - 14, fill=HIJAU_TUA, width=3)   # antena
        c.create_line(hx + 42, hy + 2, hx + 50, hy - 14, fill=HIJAU_TUA, width=3)
        c.create_oval(hx, hy, hx + 60, hy + 60, fill=HIJAU, outline="")
        for ex in (hx + 19, hx + 41):                        # kacamata bulat khas kutu buku
            c.create_oval(ex - 10, hy + 15, ex + 10, hy + 35, fill="white", outline=KACAMATA, width=3)
        c.create_line(hx + 29, hy + 25, hx + 31, hy + 25, fill=KACAMATA, width=3)
        self._wajah(c, hx, hy)

    @abstractmethod
    def _wajah(self, c, hx, hy):
        """Gambar mata/alis/mulut sesuai ekspresi."""

    @staticmethod
    def _pupil(c, ex, ey, r=3):
        c.create_oval(ex - r, ey - r, ex + r, ey + r, fill=TINTA, outline="")


class KubuSenang(Maskot):
    PESAN_DEFAULT = "Semua aman terkendali!"

    def _wajah(self, c, hx, hy):
        self._pupil(c, hx + 19, hy + 25)
        self._pupil(c, hx + 41, hy + 25)
        c.create_arc(hx + 18, hy + 34, hx + 42, hy + 52, start=200, extent=140,
                     style="arc", outline=TINTA, width=2)


class KubuCemas(Maskot):
    PESAN_DEFAULT = "Hmm, ada stok yang menipis..."

    def _wajah(self, c, hx, hy):
        self._pupil(c, hx + 16, hy + 25, 2)
        self._pupil(c, hx + 38, hy + 25, 2)
        c.create_line(hx + 20, hy + 46, hx + 25, hy + 43, hx + 30, hy + 46, hx + 35, hy + 43, hx + 40, hy + 46,
                      fill=TINTA, width=2)
        c.create_oval(hx + 50, hy + 8, hx + 57, hy + 20, fill="#74B9FF", outline="")   # keringat


class KubuMarah(Maskot):
    PESAN_DEFAULT = "Ada yang terlambat mengembalikan buku!"

    def _wajah(self, c, hx, hy):
        self._pupil(c, hx + 19, hy + 26)
        self._pupil(c, hx + 41, hy + 26)
        c.create_line(hx + 8, hy + 8, hx + 26, hy + 16, fill=TINTA, width=3)           # alis miring
        c.create_line(hx + 52, hy + 8, hx + 34, hy + 16, fill=TINTA, width=3)
        c.create_arc(hx + 18, hy + 40, hx + 42, hy + 58, start=20, extent=140,
                     style="arc", outline=TINTA, width=2)
        c.create_oval(hx + 4, hy + 38, hx + 14, hy + 46, fill="#FF7675", outline="")    # pipi merah
        c.create_oval(hx + 46, hy + 38, hx + 56, hy + 46, fill="#FF7675", outline="")


class KubuTidur(Maskot):
    PESAN_DEFAULT = "Zzz... belum ada aktivitas."

    def _wajah(self, c, hx, hy):
        for ex in (hx + 19, hx + 41):
            c.create_line(ex - 6, hy + 26, ex + 6, hy + 26, fill=TINTA, width=2)
        c.create_oval(hx + 25, hy + 42, hx + 35, hy + 50, outline=TINTA, width=2)
        c.create_text(hx + 66, hy - 4, text="Zzz", fill="#6C5CE7", font=("Segoe UI", 12, "bold"))


class KubuMelompat(Maskot):
    PESAN_DEFAULT = "Yeay, berhasil!"
    LOMPAT = -14

    def _wajah(self, c, hx, hy):
        for ex in (hx + 19, hx + 41):                       # mata ^ ^
            c.create_arc(ex - 6, hy + 21, ex + 6, hy + 33, start=0, extent=180,
                         style="arc", outline=TINTA, width=2)
        c.create_oval(hx + 22, hy + 38, hx + 38, hy + 54, fill="#E17055", outline=TINTA, width=2)
        for dx, dy, warna in ((-14, -6, "#FDCB6E"), (74, 4, "#FF7675"), (66, -18, "#74B9FF")):   # konfeti
            c.create_oval(hx + dx - 4, hy + dy - 4, hx + dx + 4, hy + dy + 4, fill=warna, outline="")


# Peta kejadian -> ekspresi, supaya UI cukup memanggil reaksi("lunas", "...")
_REAKSI = {
    "senang": KubuSenang, "cemas": KubuCemas, "marah": KubuMarah,
    "tidur": KubuTidur, "lompat": KubuMelompat,
    "pinjam": KubuSenang, "denda": KubuMarah, "lunas": KubuMelompat, "gagal": KubuCemas,
}


def reaksi(kejadian, pesan=None):
    return _REAKSI.get(kejadian, KubuSenang)(pesan)


def pilih_maskot(stat, nama=""):
    """Pilih ekspresi Kubu berdasarkan statistik perpustakaan (dipakai di Dashboard)."""
    if stat.get("terlambat", 0) > 0:
        return KubuMarah(f"{stat['terlambat']} buku telat dikembalikan!")
    if stat.get("stok_menipis", 0) > 0:
        return KubuCemas(f"{stat['stok_menipis']} judul stoknya tinggal sedikit.")
    if stat.get("dipinjam", 0) == 0:
        return KubuTidur("Zzz... belum ada yang meminjam.")
    return KubuSenang(f"Halo, {nama}! Semua aman terkendali.")
