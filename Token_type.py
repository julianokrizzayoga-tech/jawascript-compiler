
class TipeToken:
    """
    Konstanta untuk semua tipe token yang dikenali oleh Lexer JawaScript.

    7 Tipe Token Wajib (sesuai rubrik tugas besar):
      1. KEYWORD    - kata kunci bahasa (yen, nalika, tulis, dll)
      2. IDENTIFIER - nama variabel/fungsi buatan pengguna
      3. NUMBER     - angka (integer atau float)
      4. STRING     - teks yang diapit kutip ganda
      5. OPERATOR   - simbol operasi (+, -, *, /, =, ==, !=, dll)
      6. DELIMITER  - tanda pemisah struktur ((, ), {, }, ,)
      7. EOF        - penanda akhir input

    Tipe tambahan:
      NEWLINE - baris baru (dipakai parser untuk memisahkan statement)
    """

    
    KEYWORD    = "KEYWORD"
    IDENTIFIER = "IDENTIFIER"
    NUMBER     = "NUMBER"
    STRING     = "STRING"
    OPERATOR   = "OPERATOR"
    DELIMITER  = "DELIMITER"
    EOF        = "EOF"

    
    NEWLINE    = "NEWLINE"

    @classmethod
    def semua_tipe(cls):
        """Mengembalikan semua tipe token yang tersedia."""
        return [
            cls.KEYWORD, cls.IDENTIFIER, cls.NUMBER, cls.STRING,
            cls.OPERATOR, cls.DELIMITER, cls.NEWLINE, cls.EOF,
        ]

    @classmethod
    def tipe_wajib(cls):
        """Mengembalikan 7 tipe token wajib sesuai rubrik."""
        return [
            cls.KEYWORD, cls.IDENTIFIER, cls.NUMBER, cls.STRING,
            cls.OPERATOR, cls.DELIMITER, cls.EOF,
        ]




OPERATOR_DUA_KARAKTER = {
    "==",  # sama dengan
    "!=",  # tidak sama dengan
    ">=",  # lebih besar atau sama
    "<=",  # lebih kecil atau sama
}

OPERATOR_SATU_KARAKTER = {
    "+",  # tambah
    "-",  # kurang
    "*",  # kali
    "/",  # bagi
    "=",  # assignment
    ">",  # lebih besar
    "<",  # lebih kecil
}

SEMUA_OPERATOR = OPERATOR_DUA_KARAKTER | OPERATOR_SATU_KARAKTER




KARAKTER_DELIMITER = {
    "(",  # kurung buka
    ")",  # kurung tutup
    "{",  # kurung kurawal buka (blok)
    "}",  # kurung kurawal tutup (blok)
    ",",  # koma (pemisah argumen)
}




if __name__ == "__main__":
    print("=== DEFINISI TOKEN JAWASCRIPT ===\n")

    print("7 Tipe Token Wajib:")
    for i, tipe in enumerate(TipeToken.tipe_wajib(), 1):
        print(f"  {i}. {tipe}")

    print(f"\nSemua Tipe Token ({len(TipeToken.semua_tipe())}):")
    for tipe in TipeToken.semua_tipe():
        print(f"  - {tipe}")

    print(f"\nOperator 2 karakter: {sorted(OPERATOR_DUA_KARAKTER)}")
    print(f"Operator 1 karakter: {sorted(OPERATOR_SATU_KARAKTER)}")
    print(f"Delimiter           : {sorted(KARAKTER_DELIMITER)}"