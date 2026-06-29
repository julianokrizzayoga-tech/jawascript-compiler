
import sys

from jawa_lexer import Lexer
from jawa_parser import Parser
from jawa_ast import (
    ASTBuilder, ProgramNode,
    NumberNode, StringNode, BooleanNode, IdentifierNode,
    BinaryOpNode, UnaryOpNode, AssignNode, IfNode, WhileNode,
    PrintNode, BaliNode, MandegNode, TerusNode, TampaNode,
)

TIPE_ANGKA    = "angka"
TIPE_TEMBUNG  = "tembung"
TIPE_BOOLEAN  = "bener_salah"

OPERATOR_ARITMATIKA   = {"+", "-", "*", "/"}
OPERATOR_PERBANDINGAN = {"==", "!=", ">", "<", ">=", "<="}


class SymbolTable:
    def __init__(self):
        self.tabel = {}

    def sudah_ada(self, nama):
        return nama in self.tabel

    def deklarasikan(self, nama, tipe, baris):
        self.tabel[nama] = {"tipe": tipe, "baris_deklarasi": baris}

    def ambil_tipe(self, nama):
        return self.tabel[nama]["tipe"]

    def ambil_baris_deklarasi(self, nama):
        return self.tabel[nama]["baris_deklarasi"]

    def __repr__(self):
        return "SymbolTable(" + ", ".join(
            f"{n}: {i['tipe']}" for n, i in self.tabel.items()
        ) + ")"



class SemanticAnalyzer:
    def __init__(self):
        self.symbol_table = SymbolTable()
        self.errors   = []
        self.warnings = []

    def ada_error(self):
        return len(self.errors) > 0

    def analisis(self, ast):
        stmts = ast.statements if isinstance(ast, ProgramNode) else ast
        for node in stmts:
            self._cek_statement(node)
        return not self.ada_error()


    def _cek_statement(self, node):
        if isinstance(node, AssignNode):
            self._cek_assign(node)
        elif isinstance(node, IfNode):
            self._tipe_ekspresi(node.kondisi)
            for s in node.blok_if:
                self._cek_statement(s)
            if node.blok_else:
                for s in node.blok_else:
                    self._cek_statement(s)
        elif isinstance(node, WhileNode):
            self._tipe_ekspresi(node.kondisi)
            for s in node.blok:
                self._cek_statement(s)
        elif isinstance(node, PrintNode):
            self._tipe_ekspresi(node.ekspresi)
        elif isinstance(node, BaliNode):
            if node.ekspresi:
                self._tipe_ekspresi(node.ekspresi)
        elif isinstance(node, (MandegNode, TerusNode)):
            pass
        else:
            self.errors.append(
                f"ERROR: jenis statement tidak dikenali '{type(node).__name__}'"
            )

    def _cek_assign(self, node):
        tipe = self._tipe_ekspresi(node.ekspresi)
        if tipe is None:
            return
        if self.symbol_table.sudah_ada(node.nama):
            baris_lama = self.symbol_table.ambil_baris_deklarasi(node.nama)
            self.warnings.append(
                f"WARNING [baris {node.baris}]: variabel '{node.nama}' "
                f"sudah ada di baris {baris_lama} (redeclaration)"
            )
        self.symbol_table.deklarasikan(node.nama, tipe, node.baris)

    def _tipe_ekspresi(self, node):
        if isinstance(node, NumberNode):
            return TIPE_ANGKA
        if isinstance(node, StringNode):
            return TIPE_TEMBUNG
        if isinstance(node, BooleanNode):
            return TIPE_BOOLEAN
        if isinstance(node, TampaNode):
            return TIPE_TEMBUNG
        if isinstance(node, IdentifierNode):
            if not self.symbol_table.sudah_ada(node.nama):
                self.errors.append(
                    f"ERROR [baris {node.baris}]: variabel '{node.nama}' "
                    f"durung dideklarasikake"
                )
                return None
            return self.symbol_table.ambil_tipe(node.nama)
        if isinstance(node, UnaryOpNode):
            return self._tipe_ekspresi(node.operand)
        if isinstance(node, BinaryOpNode):
            tipe_kiri  = self._tipe_ekspresi(node.kiri)
            tipe_kanan = self._tipe_ekspresi(node.kanan)
            if tipe_kiri is None or tipe_kanan is None:
                return None
            if tipe_kiri != tipe_kanan:
                self.errors.append(
                    f"ERROR [baris {node.baris}]: operasi '{node.operator}' antara "
                    f"'{tipe_kiri}' lan '{tipe_kanan}' ora kompatibel"
                )
                return None
            if node.operator in OPERATOR_PERBANDINGAN:
                return TIPE_BOOLEAN
            if node.operator in OPERATOR_ARITMATIKA:
                if tipe_kiri == TIPE_TEMBUNG and node.operator != "+":
                    self.errors.append(
                        f"ERROR [baris {node.baris}]: operator '{node.operator}' "
                        f"ora berlaku kanggo tipe 'tembung'"
                    )
                    return None
                return tipe_kiri
        self.errors.append(
            f"ERROR: ekspresi tidak dikenali '{type(node).__name__}'"
        )
        return None

    def tampilkan_hasil(self):
        for w in self.warnings:
            print(w)
        if self.errors:
            for e in self.errors:
                print(e)
            print(f"\nSemantic Analysis: GAGAL ({len(self.errors)} error)")
        else:
            print("[OK] Semantic Analysis: LULUS")
            print(f"     Symbol Table: {self.symbol_table}")


def jalankan_dari_kode(kode_sumber):
    """Bangun AST dari string lalu analisis secara semantik."""
    tokens    = Lexer(kode_sumber).tokenisasi()
    parse_tree = Parser(tokens).parse()
    ast        = ASTBuilder().bangun(parse_tree)

    analyzer = SemanticAnalyzer()
    analyzer.analisis(ast)
    analyzer.tampilkan_hasil()
    return analyzer


if __name__ == "__main__":
    if len(sys.argv) >= 2:
        path_file = sys.argv[1]
        try:
            with open(path_file, "r", encoding="utf-8") as f:
                kode = f.read()
        except FileNotFoundError:
            print(f"ERROR: file '{path_file}' tidak ditemukan.")
            sys.exit(1)

        print(f"=== Semantic Analysis: {path_file} ===\n")
        jalankan_dari_kode(kode)

    else:
   
        print("=== Demo Semantic Analysis ===\n")

        contoh_ok = """\
x = 10
y = 20
z = x + y
tulis(z)
"""

        contoh_error = """\
a = 10
b = "halo"
c = a + b
tulis(d)
"""

        print("--- [1] Kode valid ---")
        print(contoh_ok)
        jalankan_dari_kode(contoh_ok)

        print("\n--- [2] Kode dengan error ---")
        print(contoh_error)
        jalankan_dari_kode(contoh_error)