import sys
import copy

from jawa_lexer import Lexer
from jawa_parser import Parser
from jawa_ast import (
    ASTBuilder, ProgramNode,
    NumberNode, StringNode, BooleanNode,
    BinaryOpNode, UnaryOpNode, AssignNode, IfNode, WhileNode,
    PrintNode, BaliNode, MandegNode, TerusNode,
)

OPERATOR_PEMBANDING = {"==", "!=", ">", "<", ">=", "<="}


class CodeOptimizer:
    def __init__(self):
        self.log = []

    def optimisasi(self, ast):
        self.log = []
        ast.statements = self._optimisasi_blok(ast.statements)
        ast.children   = list(ast.statements)
        return ast

    def _optimisasi_blok(self, daftar_stmt):
        hasil = []
        for i, stmt in enumerate(daftar_stmt):
            stmt_baru = self._optimisasi_stmt(stmt)
            hasil.append(stmt_baru)
            if isinstance(stmt_baru, (BaliNode, MandegNode, TerusNode)):
                sisa = daftar_stmt[i + 1:]
                if sisa:
                    nama = {
                        BaliNode:   "bali",
                        MandegNode: "mandeg",
                        TerusNode:  "terus",
                    }[type(stmt_baru)]
                    self.log.append(
                        f"Dead Code Elimination [baris {stmt_baru.baris}]: "
                        f"{len(sisa)} statement setelah '{nama}' dihapus (unreachable)"
                    )
                break
        return hasil

    def _optimisasi_stmt(self, stmt):
        if isinstance(stmt, AssignNode):
            stmt.ekspresi = self._fold(stmt.ekspresi)
        elif isinstance(stmt, IfNode):
            stmt.kondisi   = self._fold(stmt.kondisi)
            stmt.blok_if   = self._optimisasi_blok(stmt.blok_if)
            stmt.blok_yen  = stmt.blok_if
            if stmt.blok_else:
                stmt.blok_else   = self._optimisasi_blok(stmt.blok_else)
                stmt.blok_liyane = stmt.blok_else
        elif isinstance(stmt, WhileNode):
            stmt.kondisi = self._fold(stmt.kondisi)
            stmt.blok    = self._optimisasi_blok(stmt.blok)
        elif isinstance(stmt, PrintNode):
            stmt.ekspresi = self._fold(stmt.ekspresi)
        elif isinstance(stmt, BaliNode) and stmt.ekspresi:
            stmt.ekspresi = self._fold(stmt.ekspresi)
        return stmt

    def _fold(self, node):
        if isinstance(node, BinaryOpNode):
            node.kiri  = self._fold(node.kiri)
            node.kanan = self._fold(node.kanan)

            if isinstance(node.kiri, NumberNode) and isinstance(node.kanan, NumberNode):
                hasil = self._hitung(node.kiri.value, node.operator, node.kanan.value)
                if hasil is not None:
                    self.log.append(
                        f"Constant Folding [baris {node.baris}]: "
                        f"{node.kiri.value} {node.operator} {node.kanan.value} -> {hasil}"
                    )
                    if isinstance(hasil, bool):
                        return BooleanNode("bener" if hasil else "salah", node.baris)
                    return NumberNode(str(hasil), node.baris)

            if (isinstance(node.kiri, StringNode)
                    and isinstance(node.kanan, StringNode)
                    and node.operator == "+"):
                hasil = node.kiri.value + node.kanan.value
                self.log.append(
                    f"Constant Folding [baris {node.baris}]: "
                    f"string concatenation -> \"{hasil}\""
                )
                return StringNode(hasil, node.baris)

        return node

    def _hitung(self, kiri, op, kanan):
        try:
            if op == "+": return kiri + kanan
            if op == "-": return kiri - kanan
            if op == "*": return kiri * kanan
            if op == "/":
                if kanan == 0:
                    return None
                h = kiri / kanan
                return (
                    int(h)
                    if isinstance(kiri, int) and isinstance(kanan, int) and kiri % kanan == 0
                    else h
                )
            peta = {
                "==": kiri == kanan, "!=": kiri != kanan,
                ">":  kiri >  kanan, "<":  kiri <  kanan,
                ">=": kiri >= kanan, "<=": kiri <= kanan,
            }
            if op in peta:
                return peta[op]
        except Exception:
            return None
        return None

    def tampilkan_log(self):
        if self.log:
            for entri in self.log:
                print(entri)
        else:
            print("(tidak ada optimisasi yang dilakukan)")


def jalankan_dari_kode(kode_sumber):
    tokens     = Lexer(kode_sumber).tokenisasi()
    parse_tree = Parser(tokens).parse()
    ast        = ASTBuilder().bangun(parse_tree)

    optimizer = CodeOptimizer()
    optimizer.optimisasi(ast)
    optimizer.tampilkan_log()
    return optimizer, ast


if __name__ == "__main__":
    if len(sys.argv) >= 2:
        path_file = sys.argv[1]
        try:
            with open(path_file, "r", encoding="utf-8") as f:
                kode = f.read()
        except FileNotFoundError:
            print(f"ERROR: file '{path_file}' tidak ditemukan.")
            sys.exit(1)

        print(f"=== Code Optimizer: {path_file} ===\n")
        jalankan_dari_kode(kode)

    else:
        print("=== Demo Code Optimizer ===\n")

        contoh_folding = "x = 3 + 4\ny = x * 2\nz = 10 - 3\ntulis(z + 1)\n"
        contoh_deadcode = "x = 5\nbali x\ny = 10\ntulis(y)\n"
        contoh_string = "s = \"Jawa\" + \"Script\"\ntulis(s)\n"

        print("--- [1] Constant Folding: angka ---")
        print(contoh_folding)
        jalankan_dari_kode(contoh_folding)

        print("\n--- [2] Dead Code Elimination ---")
        print(contoh_deadcode)
        jalankan_dari_kode(contoh_deadcode)

        print("\n--- [3] Constant Folding: string ---")
        print(contoh_string)
        jalankan_dari_kode(contoh_string)