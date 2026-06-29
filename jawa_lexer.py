
from design import KEYWORDS, JawaLexerError


class TipeToken:
    KEYWORD    = "KEYWORD"
    IDENTIFIER = "IDENTIFIER"
    NUMBER     = "NUMBER"
    STRING     = "STRING"
    OPERATOR   = "OPERATOR"
    DELIMITER  = "DELIMITER"
    NEWLINE    = "NEWLINE"
    EOF        = "EOF"



class Token:
    def __init__(self, jenis, nilai, baris, kolom):
        self.jenis = jenis
        self.nilai = nilai
        self.baris = baris
        self.kolom = kolom

    def __repr__(self):
        return f"Token({self.jenis}, {repr(self.nilai)}, baris={self.baris}, kolom={self.kolom})"



OPERATOR_DUA_KARAKTER = {"==", "!=", ">=", "<="}
OPERATOR_SATU_KARAKTER = {"+", "-", "*", "/", "=", ">", "<"}
KARAKTER_DELIMITER = {"(", ")", "{", "}", ","}


class Lexer:
    def __init__(self, source_code):
        self.source  = source_code
        self.posisi  = 0
        self.baris   = 1
        self.kolom   = 1
        self.panjang = len(source_code)
        self.tokens  = []

    def karakter_sekarang(self):
        if self.posisi < self.panjang:
            return self.source[self.posisi]
        return None

    def intip_karakter(self):
        pos = self.posisi + 1
        if pos < self.panjang:
            return self.source[pos]
        return None

    def maju(self):
        if self.posisi < self.panjang:
            if self.source[self.posisi] == '\n':
                self.baris += 1
                self.kolom = 1
            else:
                self.kolom += 1
            self.posisi += 1

    def tambah_token(self, jenis, nilai, baris, kolom):
        self.tokens.append(Token(jenis, nilai, baris, kolom))

    def lewati_spasi(self):
        while self.karakter_sekarang() is not None and self.karakter_sekarang() in (' ', '\t', '\r'):
            self.maju()

    def lewati_komentar(self):
        while self.karakter_sekarang() is not None and self.karakter_sekarang() != '\n':
            self.maju()

    def baca_angka(self):
        baris_awal, kolom_awal = self.baris, self.kolom
        hasil = ""
        sudah_ada_titik = False
        while self.karakter_sekarang() is not None:
            kar = self.karakter_sekarang()
            if kar.isdigit():
                hasil += kar
                self.maju()
            elif kar == '.' and not sudah_ada_titik:
                berikutnya = self.intip_karakter()
                if berikutnya is not None and berikutnya.isdigit():
                    sudah_ada_titik = True
                    hasil += kar
                    self.maju()
                else:
                    break
            else:
                break
        self.tambah_token(TipeToken.NUMBER, hasil, baris_awal, kolom_awal)

    def baca_string(self):
        baris_awal, kolom_awal = self.baris, self.kolom
        self.maju()  # lewati kutip pembuka
        hasil = ""
        while self.karakter_sekarang() is not None:
            kar = self.karakter_sekarang()
            if kar == '\\':
                self.maju()
                kar_escape = self.karakter_sekarang()
                if kar_escape is None:
                    raise JawaLexerError("String tidak lengkap", baris=self.baris, kolom=self.kolom)
                peta = {'n': '\n', 't': '\t', '\\': '\\', '"': '"'}
                hasil += peta.get(kar_escape, kar_escape)
                self.maju()
            elif kar == '"':
                self.maju()
                self.tambah_token(TipeToken.STRING, hasil, baris_awal, kolom_awal)
                return
            elif kar == '\n':
                raise JawaLexerError("String tidak boleh mengandung baris baru", baris=baris_awal, kolom=kolom_awal)
            else:
                hasil += kar
                self.maju()
        raise JawaLexerError("String tidak ditutup", baris=baris_awal, kolom=kolom_awal)

    def baca_identifier_atau_keyword(self):
        baris_awal, kolom_awal = self.baris, self.kolom
        hasil = ""
        while self.karakter_sekarang() is not None:
            kar = self.karakter_sekarang()
            if kar.isalnum() or kar == '_':
                hasil += kar
                self.maju()
            else:
                break
        jenis = TipeToken.KEYWORD if hasil in KEYWORDS else TipeToken.IDENTIFIER
        self.tambah_token(jenis, hasil, baris_awal, kolom_awal)

    def baca_operator(self):
        baris_awal, kolom_awal = self.baris, self.kolom
        kar = self.karakter_sekarang()
        berikutnya = self.intip_karakter()
        if berikutnya is not None and (kar + berikutnya) in OPERATOR_DUA_KARAKTER:
            self.maju(); self.maju()
            self.tambah_token(TipeToken.OPERATOR, kar + berikutnya, baris_awal, kolom_awal)
            return
        self.maju()
        self.tambah_token(TipeToken.OPERATOR, kar, baris_awal, kolom_awal)

    def tokenisasi(self):
        while self.karakter_sekarang() is not None:
            kar = self.karakter_sekarang()
            if kar in (' ', '\t', '\r'):
                self.lewati_spasi(); continue
            if kar == '\n':
                self.tambah_token(TipeToken.NEWLINE, '\\n', self.baris, self.kolom)
                self.maju(); continue
            if kar == '#':
                self.lewati_komentar(); continue
            if kar.isdigit():
                self.baca_angka(); continue
            if kar == '"':
                self.baca_string(); continue
            if kar.isalpha() or kar == '_':
                self.baca_identifier_atau_keyword(); continue
            if kar == '!':
                if self.intip_karakter() == '=':
                    self.baca_operator(); continue
                raise JawaLexerError("Karakter '!' tidak valid tanpa '='", baris=self.baris, kolom=self.kolom)
            if kar in OPERATOR_SATU_KARAKTER:
                self.baca_operator(); continue
            if kar in KARAKTER_DELIMITER:
                b, k = self.baris, self.kolom
                self.maju()
                self.tambah_token(TipeToken.DELIMITER, kar, b, k); continue
            raise JawaLexerError(f"Karakter tidak dikenali: '{kar}'", baris=self.baris, kolom=self.kolom)
        self.tambah_token(TipeToken.EOF, "EOF", self.baris, self.kolom)
        return self.tokens


def tampilkan_tokens(daftar_token):
    print(f"{'No.':<5} {'Jenis':<12} {'Nilai':<20} {'Baris':<7} {'Kolom':<7}")
    print("-" * 55)
    for i, token in enumerate(daftar_token, 1):
        nilai_tampil = repr(token.nilai) if token.jenis == TipeToken.STRING else token.nilai
        print(f"{i:<5} {token.jenis:<12} {nilai_tampil:<20} {token.baris:<7} {token.kolom:<7}")

if __name__ == "__main__":
    contoh = 'x = 10\ntulis(x + 5)\nyen x > 0 {\n    tulis("positif")\n}'
    lexer = Lexer(contoh)
    tokens = lexer.tokenisasi()
    tampilkan_tokens(tokens)