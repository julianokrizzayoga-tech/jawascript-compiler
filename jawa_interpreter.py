
from jawa_lexer  import Lexer
from jawa_parser import Parser
from jawa_ast    import (
    ASTBuilder, ProgramNode,
    NumberNode, StringNode, BooleanNode, IdentifierNode,
    BinaryOpNode, AssignNode, IfNode, WhileNode,
    PrintNode, BaliNode, MandegNode, TerusNode, TampaNode,
)



class BaliSignal(Exception):
    """Sinyal untuk menghentikan eksekusi fungsi (return)."""
    def __init__(self, nilai=None):
        self.nilai = nilai

class MandegSignal(Exception):
    """Sinyal untuk menghentikan perulangan (break)."""
    pass

class TerusSignal(Exception):
    """Sinyal untuk melanjutkan iterasi berikutnya (continue)."""
    pass


class Interpreter:
    """
    Mengeksekusi AST JawaScript secara langsung (tree-walk interpreter).
    Mengikuti gaya evaluator.py dari praktikum sebelumnya, diperluas
    untuk mendukung statement lengkap (if, while, tulis, dll).
    """

    def __init__(self):
        self.lingkungan = {}   

    def jalankan(self, ast):
        """Titik masuk utama: eksekusi seluruh program."""
        stmts = ast.statements if isinstance(ast, ProgramNode) else ast
        for stmt in stmts:
            self._eksekusi(stmt)


    def _eksekusi(self, node):
        if isinstance(node, AssignNode):
            nilai = self._evaluasi(node.ekspresi)
            self.lingkungan[node.nama] = nilai

        elif isinstance(node, PrintNode):
            nilai = self._evaluasi(node.ekspresi)
            print(nilai)

        elif isinstance(node, IfNode):
            kondisi = self._evaluasi(node.kondisi)
            if kondisi:
                for stmt in node.blok_if:
                    self._eksekusi(stmt)
            elif node.blok_else:
                for stmt in node.blok_else:
                    self._eksekusi(stmt)

        elif isinstance(node, WhileNode):
            while self._evaluasi(node.kondisi):
                try:
                    for stmt in node.blok:
                        self._eksekusi(stmt)
                except MandegSignal:
                    break
                except TerusSignal:
                    continue

        elif isinstance(node, BaliNode):
            nilai = self._evaluasi(node.ekspresi) if node.ekspresi else None
            raise BaliSignal(nilai)

        elif isinstance(node, MandegNode):
            raise MandegSignal()

        elif isinstance(node, TerusNode):
            raise TerusSignal()

        else:
            raise RuntimeError(f"Statement tidak dikenali: '{type(node).__name__}'")


    def _evaluasi(self, node):
        """
        Mengevaluasi ekspresi dan mengembalikan nilainya.
        Mirip dengan evaluator.py di praktikum (post-order traversal).
        """
        if isinstance(node, NumberNode):
            return node.value

        if isinstance(node, StringNode):
            return node.value

        if isinstance(node, BooleanNode):
            return node.nilai

        if isinstance(node, IdentifierNode):
            if node.nama not in self.lingkungan:
                raise RuntimeError(f"Variabel '{node.nama}' durung dideklarasikake")
            return self.lingkungan[node.nama]

        if isinstance(node, TampaNode):
            prompt = node.prompt if node.prompt else ""
            return input(prompt)

        if isinstance(node, BinaryOpNode):
            kiri  = self._evaluasi(node.kiri)
            kanan = self._evaluasi(node.kanan)
            return self._hitung(node.operator, kiri, kanan, node.baris)

        raise RuntimeError(f"Ekspresi tidak dikenali: '{type(node).__name__}'")

    def _hitung(self, operator, kiri, kanan, baris=None):
        """Menghitung hasil operasi biner (aritmatika + perbandingan)."""
        try:
            if operator == "+":  return kiri + kanan
            if operator == "-":  return kiri - kanan
            if operator == "*":  return kiri * kanan
            if operator == "/":
                if kanan == 0:
                    raise ZeroDivisionError("Pembagian dengan nol tidak diizinkan")
                return kiri / kanan
            if operator == "==": return kiri == kanan
            if operator == "!=": return kiri != kanan
            if operator == ">":  return kiri > kanan
            if operator == "<":  return kiri < kanan
            if operator == ">=": return kiri >= kanan
            if operator == "<=": return kiri <= kanan
        except TypeError as e:
            raise RuntimeError(f"[baris {baris}] Operasi tidak valid: {e}")
        raise RuntimeError(f"Operator tidak dikenali: '{operator}'")

    def tampilkan_lingkungan(self):
        """Menampilkan semua variabel yang tersimpan (mirip Symbol Table)."""
        if not self.lingkungan:
            print("  (Tidak ada variabel)")
            return
        print(f"  {'Nama':<15} {'Nilai'}")
        print("  " + "-" * 30)
        for nama, nilai in self.lingkungan.items():
            print(f"  {nama:<15} {repr(nilai)}")



if __name__ == "__main__":
    print("=== INTERPRETER JAWASCRIPT ===\n")

    contoh = '''\
x = 10
y = 3
tulis(x + y)
tulis(x - y)
tulis(x * y)

yen x > y {
    tulis("x luwih gedhe saka y")
} yen ora {
    tulis("y luwih gedhe saka x")
}

hitung = 1
nalika hitung <= 5 {
    tulis(hitung)
    hitung = hitung + 1
}'''

    print("Source Code JawaScript:")
    print(contoh)
    print("\nHasil Eksekusi:")
    print("-" * 40)

    try:
        tokens     = Lexer(contoh).tokenisasi()
        parse_tree = Parser(tokens).parse()
        ast        = ASTBuilder().bangun(parse_tree)

        interpreter = Interpreter()
        interpreter.jalankan(ast)

        print("-" * 40)
        print("\nVariabel di Lingkungan:")
        interpreter.tampilkan_lingkungan()

    except Exception as e:
        print(f"Error: {e}")