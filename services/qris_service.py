"""Layanan QRIS (SIMULASI). Membuat dan memverifikasi payload berformat QRIS/EMV-QR (TLV + CRC16).
Bukan transaksi bank sungguhan: tidak ada uang yang berpindah. Library eksternal (qrcode, opencv)
di-import saat dipakai supaya aplikasi tetap bisa berjalan walau belum terpasang."""


class LayananQRIS:
    MERCHANT = "SIPUSTA UNESA"
    KOTA = "SURABAYA"

    @staticmethod
    def _tlv(tag, nilai):
        return f"{tag}{len(nilai):02d}{nilai}"

    @staticmethod
    def crc16(data):
        """CRC16-CCITT (poly 0x1021, init 0xFFFF) sesuai standar EMV QR."""
        crc = 0xFFFF
        for byte in data.encode("utf-8"):
            crc ^= byte << 8
            for _ in range(8):
                crc = ((crc << 1) ^ 0x1021) if crc & 0x8000 else (crc << 1)
                crc &= 0xFFFF
        return f"{crc:04X}"

    @classmethod
    def buat_payload(cls, nominal, referensi):
        t = cls._tlv
        akun = t("00", "ID.SIPUSTA.SIMULASI") + t("01", "SIM0000001")
        isi = (t("00", "01") + t("01", "12")            # versi payload, 12 = QR dinamis
               + t("26", akun)                          # info merchant
               + t("52", "5942") + t("53", "360")       # kategori toko buku, mata uang IDR
               + t("54", str(int(nominal)))             # nominal
               + t("58", "ID") + t("59", cls.MERCHANT) + t("60", cls.KOTA)
               + t("62", t("05", referensi))            # nomor referensi transaksi
               + "6304")
        return isi + cls.crc16(isi)

    @staticmethod
    def urai(payload):
        """Pecah payload TLV tingkat atas menjadi dict {tag: nilai}."""
        hasil, i = {}, 0
        while i + 4 <= len(payload):
            tag = payload[i:i + 2]
            try:
                panjang = int(payload[i + 2:i + 4])
            except ValueError:
                break
            hasil[tag] = payload[i + 4:i + 4 + panjang]
            i += 4 + panjang
        return hasil

    @classmethod
    def verifikasi(cls, payload, nominal, referensi):
        """Cek CRC, nominal, dan referensi. True bila semuanya cocok."""
        if not payload or len(payload) < 8:
            return False
        if cls.crc16(payload[:-4]) != payload[-4:]:
            return False
        bidang = cls.urai(payload)
        if bidang.get("54") != str(int(nominal)):
            return False
        return cls.urai(bidang.get("62", "")).get("05") == referensi

    # ------------------------------------------------------------------ gambar & scan
    @staticmethod
    def buat_gambar(payload, ukuran=260):
        try:
            import qrcode
        except ImportError:
            raise RuntimeError("Library qrcode belum terpasang: pip install qrcode[pil]")
        return qrcode.make(payload).convert("RGB").resize((ukuran, ukuran))

    @staticmethod
    def _cv2():
        try:
            import cv2
        except ImportError:
            raise RuntimeError("OpenCV belum terpasang: pip install opencv-python")
        return cv2

    @classmethod
    def scan_gambar(cls, path):
        cv2 = cls._cv2()
        img = cv2.imread(path)
        if img is None:
            return None
        teks, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
        return teks or None

    @classmethod
    def scan_kamera(cls, batas_detik=25):
        """Buka webcam, scan QR sampai terbaca, tekan Q untuk batal."""
        import time
        cv2 = cls._cv2()
        kamera = cv2.VideoCapture(0)
        if not kamera.isOpened():
            raise RuntimeError("Kamera tidak ditemukan / tidak bisa dibuka")
        detektor, mulai, hasil = cv2.QRCodeDetector(), time.time(), None
        try:
            while time.time() - mulai < batas_detik:
                ok, frame = kamera.read()
                if not ok:
                    break
                teks, _, _ = detektor.detectAndDecode(frame)
                if teks:
                    hasil = teks
                    break
                cv2.imshow("Scan QRIS SIPUSTA - tekan Q untuk batal", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
        finally:
            kamera.release()
            cv2.destroyAllWindows()
        return hasil
