class SymbolTable:
   
    def __init__(self):
        self.tabel = {}

    def deklarasikan(self, nama, tipe, baris):
        self.tabel[nama] = {
            "tipe": tipe,
            "nilai": None,
            "baris_deklarasi": baris
        }

    def sudah_ada(self, nama):
        return nama in self.tabel

    def ambil_tipe(self, nama):
        return self.tabel[nama]["tipe"]

    def set_nilai(self, nama, nilai):
        self.tabel[nama]["nilai"] = nilai

    def ambil_nilai(self, nama):
        return self.tabel[nama]["nilai"]

    def tampilkan(self):
        if not self.tabel:
            print("Symbol Table kosong.")
            return
        print(f"{'Nama':<15} {'Tipe':<15} {'Baris':<10} {'Nilai'}")
        print("-" * 50)
        for nama, info in self.tabel.items():
            print(f"{nama:<15} {info['tipe']:<15} {info['baris_deklarasi']:<10} {info['nilai']}")

    def __repr__(self):
        return f"SymbolTable({list(self.tabel.keys())})"


if __name__ == "__main__":
    st = SymbolTable()
    st.deklarasikan("x", "angka", 1)
    st.deklarasikan("nama", "tembung", 2)
    st.set_nilai("x", 10)
    st.set_nilai("nama", "Jawa")
    st.tampilkan()