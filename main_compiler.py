

import sys
import io
import copy

if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from jawa_lexer    import Lexer, tampilkan_tokens
from jawa_parser   import Parser, cetak_parse_tree
from jawa_ast      import ASTBuilder, cetak_ast
from jawa_semantic import SemanticAnalyzer
from jawa_optimizer import CodeOptimizer
from jawa_generator import CodeGenerator
from design        import JawaLexerError, JawaParserError

CONTOH_PROGRAM = '''\
tulis("Halo Dunia")

x = 10
y = 5
tulis(x + y)

yen x > y {
    tulis("x luwih gedhe")
} yen ora {
    tulis("y luwih gedhe")
}

nalika x > 0 {
    tulis(x)
    x = x - 1
}'''


def baca_kode_manual():
    print("Masukkan kode sumber (ketik 'SELESAI' untuk mengakhiri):")
    baris = []
    while True:
        try:
            baris_input = input()
        except EOFError:
            break
        if baris_input.strip() == "SELESAI":
            break
        baris.append(baris_input)
    return "\n".join(baris)

def baca_kode_dari_file():
    path = input("Masukkan path file .jawa: ").strip()
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except OSError as e:
        print(f"Gagal membaca file: {e}")
        return None



def jalankan_pipeline(kode_sumber):
    # ----- TAHAP 1: LEXER -----
    print("\n" + "=" * 70)
    print("TAHAP 1: LEXICAL ANALYSIS (Tokenisasi)")
    print("=" * 70)
    try:
        lexer       = Lexer(kode_sumber)
        daftar_token = lexer.tokenisasi()
    except JawaLexerError as e:
        print(f"\nGagal tokenisasi: {e}"); return
    tampilkan_tokens(daftar_token)
    print(f"\nTotal token: {len(daftar_token)}")

    # ----- TAHAP 2: PARSER -----
    print("\n" + "=" * 70)
    print("TAHAP 2: SYNTAX ANALYSIS (Parse Tree)")
    print("=" * 70)
    try:
        parser     = Parser(daftar_token)
        parse_tree = parser.parse()
    except JawaParserError as e:
        print(f"\nGagal parsing: {e}"); return
    cetak_parse_tree(parse_tree)

    # ----- TAHAP 3: AST -----
    print("\n" + "=" * 70)
    print("TAHAP 3: ABSTRACT SYNTAX TREE (AST)")
    print("=" * 70)
    try:
        builder = ASTBuilder()
        ast     = builder.bangun(parse_tree)
    except Exception as e:
        print(f"\nGagal bangun AST: {e}"); return
    cetak_ast(ast)

    # ----- TAHAP 4: SEMANTIC -----
    print("\n" + "=" * 70)
    print("TAHAP 4: SEMANTIC ANALYSIS")
    print("=" * 70)
    analyzer = SemanticAnalyzer()
    analyzer.analisis(ast)
    analyzer.tampilkan_hasil()
    if analyzer.ada_error():
        print("\nCompile dihentikan karena ada error semantik."); return

    # ----- TAHAP 5: OPTIMIZER -----
    print("\n" + "=" * 70)
    print("TAHAP 5: CODE OPTIMIZATION")
    print("=" * 70)
    ast_sebelum = copy.deepcopy(ast)
    optimizer   = CodeOptimizer()
    ast_sesudah = optimizer.optimisasi(ast)

    print("\n--- AST SEBELUM OPTIMASI ---")
    cetak_ast(ast_sebelum)
    if optimizer.log:
        print("\n--- PROSES OPTIMASI ---")
        for catatan in optimizer.log:
            print(f"* {catatan}")
    else:
        print("\n(Tidak ada optimasi yang bisa diterapkan)")
    print("\n--- AST SESUDAH OPTIMASI ---")
    cetak_ast(ast_sesudah)

    # ----- TAHAP 6: CODE GENERATOR -----
    print("\n" + "=" * 70)
    print("TAHAP 6: CODE GENERATION")
    print("=" * 70)
    generator   = CodeGenerator()
    kode_python = generator.generate(ast_sesudah)
    print("\n--- Kode Python yang Dihasilkan ---")
    print(kode_python)
    path_output = generator.simpan(kode_python, "output.py")
    print(f"\nKode berhasil disimpan ke: {path_output}")

    # ----- TAHAP 7: EKSEKUSI -----
    print("\n" + "=" * 70)
    print("HASIL EVALUASI (menjalankan output.py)")
    print("=" * 70)
    try:
        exec(compile(kode_python, path_output, "exec"), {})
    except Exception as e:
        print(f"Error saat menjalankan kode: {e}")



def tampilkan_menu():
    print("\n" + "=" * 70)
    print("  MINI COMPILER BAHASA JAWA — JAWASCRIPT")
    print("=" * 70)
    print("1. Compile kode sumber (input manual)")
    print("2. Compile contoh program bawaan")
    print("3. Compile dari file .jawa")
    print("4. Keluar")

def main():
    print("=== MINI COMPILER BAHASA JAWA ===")
    while True:
        tampilkan_menu()
        pilihan = input("Pilih menu (1-4): ").strip()
        if pilihan == "1":
            kode = baca_kode_manual()
            if kode.strip():
                jalankan_pipeline(kode)
            else:
                print("Kode sumber kosong.")
        elif pilihan == "2":
            print("\n--- Contoh Program Bawaan ---")
            print(CONTOH_PROGRAM)
            jalankan_pipeline(CONTOH_PROGRAM)
        elif pilihan == "3":
            kode = baca_kode_dari_file()
            if kode:
                jalankan_pipeline(kode)
        elif pilihan == "4":
            print("Keluar dari program. Matur nuwun!")
            break
        else:
            print("Pilihan tidak valid.")

if __name__ == "__main__":
    main()