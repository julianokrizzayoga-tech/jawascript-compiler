
class ErrorEntry:
    """Satu entri error atau warning."""

    LEVEL_ERROR   = "ERROR"
    LEVEL_WARNING = "WARNING"
    LEVEL_INFO    = "INFO"

    def __init__(self, level, tahap, pesan, baris=None, kolom=None):
        self.level  = level   # ERROR / WARNING / INFO
        self.tahap  = tahap   # LEXER / PARSER / AST / SEMANTIC / OPTIMIZER / GENERATOR
        self.pesan  = pesan
        self.baris  = baris
        self.kolom  = kolom

    def __str__(self):
        lokasi = ""
        if self.baris is not None:
            lokasi = f" [baris {self.baris}"
            if self.kolom is not None:
                lokasi += f", kolom {self.kolom}"
            lokasi += "]"
        return f"[{self.level}] ({self.tahap}){lokasi}: {self.pesan}"


class ErrorHandler:
    """
    Mengelola semua error dan warning selama proses kompilasi.
    Dipakai bersama oleh Lexer, Parser, Semantic Analyzer, dll.
    """

    def __init__(self):
        self.daftar_error   = []   # Semua ErrorEntry
        self.jumlah_error   = 0
        self.jumlah_warning = 0

    def tambah_error(self, tahap, pesan, baris=None, kolom=None):
        """Mencatat error fatal ke dalam daftar."""
        entry = ErrorEntry(ErrorEntry.LEVEL_ERROR, tahap, pesan, baris, kolom)
        self.daftar_error.append(entry)
        self.jumlah_error += 1

    def tambah_warning(self, tahap, pesan, baris=None, kolom=None):
        """Mencatat peringatan (tidak fatal) ke dalam daftar."""
        entry = ErrorEntry(ErrorEntry.LEVEL_WARNING, tahap, pesan, baris, kolom)
        self.daftar_error.append(entry)
        self.jumlah_warning += 1

    def tambah_info(self, tahap, pesan):
        """Mencatat informasi tambahan."""
        entry = ErrorEntry(ErrorEntry.LEVEL_INFO, tahap, pesan)
        self.daftar_error.append(entry)

    def ada_error(self):
        """Mengembalikan True jika ada error fatal."""
        return self.jumlah_error > 0

    def bersih(self):
        """Mengembalikan True jika tidak ada error maupun warning."""
        return len(self.daftar_error) == 0

    def tampilkan_semua(self):
        """Menampilkan semua error dan warning ke terminal."""
        if self.bersih():
            print("[OK] Tidak ada error maupun warning.")
            return

        for entry in self.daftar_error:
            print(str(entry))

        print()
        print(f"Total: {self.jumlah_error} error, {self.jumlah_warning} warning")

    def tampilkan_ringkasan(self):
        """Menampilkan ringkasan status kompilasi."""
        if not self.ada_error():
            print(f"[OK] Kompilasi berhasil ({self.jumlah_warning} warning)")
        else:
            print(f"[GAGAL] Kompilasi gagal: {self.jumlah_error} error, "
                  f"{self.jumlah_warning} warning")

    def reset(self):
        """Mengosongkan semua error (untuk kompilasi ulang)."""
        self.daftar_error   = []
        self.jumlah_error   = 0
        self.jumlah_warning = 0



if __name__ == "__main__":
    print("=== DEMO ERROR HANDLER ===\n")

    handler = ErrorHandler()

    handler.tambah_info("LEXER", "Tokenisasi dimulai")
    handler.tambah_warning("LEXER", "Karakter tak dikenal dilewati", baris=3, kolom=5)
    handler.tambah_error("SEMANTIC", "variabel 'z' durung dideklarasikake", baris=7)
    handler.tambah_error("SEMANTIC", "tipe 'angka' lan 'tembung' ora kompatibel", baris=9)
    handler.tambah_warning("SEMANTIC", "variabel 'x' dideklarasikan ulang", baris=11)

    handler.tampilkan_semua()
    print()
    handler.tampilkan_ringkasan()