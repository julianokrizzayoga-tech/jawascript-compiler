
class JawaLexerError(Exception):
    def __init__(self, pesan, baris=None, kolom=None):
        self.pesan = pesan
        self.baris = baris
        self.kolom = kolom
        lokasi = f"[baris {baris}, kolom {kolom}]" if baris else ""
        super().__init__(f"LEXER ERROR {lokasi}: {pesan}")

class JawaParserError(Exception):
    def __init__(self, pesan, baris=None, kolom=None):
        self.pesan = pesan
        self.baris = baris
        self.kolom = kolom
        lokasi = f"[baris {baris}, kolom {kolom}]" if baris else "[akhir program]"
        super().__init__(f"PARSER ERROR {lokasi}: {pesan}")

class JawaSemanticError(Exception):
    pass



KEYWORDS = {
    "yen", "ora", "nalika", "kanggo",
    "tulis", "tampa", "bali",
    "mandeg", "terus", "gawe",
    "variabel", "lan", "utawa",
    "bener", "salah",
}


CONTOH_SYMBOL_TABLE = {
    "x":     {"tipe": "angka",       "baris_deklarasi": 1},
    "nama":  {"tipe": "tembung",     "baris_deklarasi": 2},
    "aktif": {"tipe": "bener_salah", "baris_deklarasi": 3},
}

class RancanganSymbolTable:
    def __init__(self):
        self.tabel = {}
    def deklarasikan(self, nama, tipe, baris):
        self.tabel[nama] = {"tipe": tipe, "baris_deklarasi": baris}
    def sudah_ada(self, nama):
        return nama in self.tabel
    def ambil_tipe(self, nama):
        return self.tabel[nama]["tipe"]


GRAMMAR_BNF = r"""
program     ::= statement*
statement   ::= assignment | if_stmt | while_stmt | print_stmt | bali_stmt | mandeg_stmt | terus_stmt
assignment  ::= [ "variabel" ] IDENTIFIER "=" expr
if_stmt     ::= "yen" condition "{" statement* "}" ( "yen" "ora" "{" statement* "}" )?
while_stmt  ::= "nalika" condition "{" statement* "}"
print_stmt  ::= "tulis" "(" expr ")"
bali_stmt   ::= "bali" expr?
mandeg_stmt ::= "mandeg"
terus_stmt  ::= "terus"
condition   ::= expr ( COMP_OP expr )?
COMP_OP     ::= "==" | "!=" | ">" | "<" | ">=" | "<="
expr        ::= term ( ("+" | "-") term )*
term        ::= factor ( ("*" | "/") factor )*
factor      ::= NUMBER | STRING | IDENTIFIER | tampa_call | "(" expr ")"
tampa_call  ::= "tampa" "(" STRING? ")"
"""



DAFTAR_KEYWORD = {
    "yen":      "if            -- mulai percabangan kondisi",
    "ora":      "else (bagian dari 'yen ora')",
    "nalika":   "while         -- perulangan selama kondisi benar",
    "kanggo":   "for           -- (dicadangkan untuk pengembangan lanjut)",
    "tulis":    "print         -- fungsi bawaan: menampilkan output",
    "tampa":    "input         -- fungsi bawaan: menerima input dari pengguna",
    "bali":     "return        -- mengembalikan nilai dari fungsi",
    "mandeg":   "break         -- menghentikan perulangan",
    "terus":    "continue      -- lanjut ke iterasi berikutnya",
    "gawe":     "function/def  -- (dicadangkan untuk pengembangan lanjut)",
    "variabel": "var/let       -- deklarasi variabel (opsional)",
    "lan":      "and",
    "utawa":    "or",
    "bener":    "true",
    "salah":    "false",
}


DAFTAR_FUNGSI_BAWAAN = {
    "tulis": {
        "deskripsi": "Menampilkan nilai ekspresi ke output (mirip print() di Python).",
        "sintaks":   "tulis(ekspresi)",
        "contoh":    'tulis("Halo Dunia")  ->  mencetak: Halo Dunia',
        "mapping_python": "print(...)",
    },
    "tampa": {
        "deskripsi": "Menerima input teks dari pengguna (mirip input() di Python).",
        "sintaks":   'tampa(["teks prompt opsional"])',
        "contoh":    'nama = tampa("Jenengmu sapa? ")',
        "mapping_python": "input(...)",
    },
}



TIPE_DATA = {
    "angka":       "Bilangan bulat atau pecahan. Contoh: 10, 3.14",
    "tembung":     'Teks/string, diapit kutip ganda. Contoh: "Halo"',
    "bener_salah": "Boolean, hasil dari operator perbandingan.",
}

if __name__ == "__main__":
    print("=" * 64)
    print(" DESAIN BAHASA JAWASCRIPT")
    print("=" * 64)
    print("\n--- Daftar Keyword ---")
    for kw, arti in DAFTAR_KEYWORD.items():
        print(f"  {kw:<10} -> {arti}")
    print("\n--- Grammar BNF ---")
    print(GRAMMAR_BNF)