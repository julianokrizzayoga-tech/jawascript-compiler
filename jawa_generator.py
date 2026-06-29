
from jawa_ast import (
    ProgramNode, NumberNode, StringNode, BooleanNode,
    IdentifierNode, BinaryOpNode, AssignNode, IfNode, WhileNode,
    PrintNode, BaliNode, MandegNode, TerusNode, TampaNode,
)

class GeneratorError(Exception):
    def __init__(self, pesan):
        super().__init__(f"ERROR GENERATOR: {pesan}")

class CodeGenerator:
    SPASI_PER_INDENT = 4

    def __init__(self):
        self.baris_output = []

    def generate(self, ast):
        self.baris_output = []
        stmts = ast.statements if isinstance(ast, ProgramNode) else ast
        self._gen_blok(stmts, level_indent=0)
        if not self.baris_output:
            self.baris_output.append("pass")
        return "\n".join(self.baris_output)

    def _tulis(self, teks, level):
        self.baris_output.append(" " * (self.SPASI_PER_INDENT * level) + teks)

    def _gen_blok(self, stmts, level_indent):
        for stmt in stmts:
            self._gen_stmt(stmt, level_indent)

    def _gen_blok_dengan_pass(self, stmts, level_indent):
        n = len(self.baris_output)
        self._gen_blok(stmts, level_indent)
        if len(self.baris_output) == n:
            self._tulis("pass", level_indent)

    def _gen_stmt(self, node, level):
        if isinstance(node, AssignNode):
            self._tulis(f"{node.nama} = {self._gen_expr(node.ekspresi)}", level)
        elif isinstance(node, PrintNode):
            self._tulis(f"print({self._gen_expr(node.ekspresi)})", level)
        elif isinstance(node, IfNode):
            self._tulis(f"if {self._gen_expr(node.kondisi)}:", level)
            self._gen_blok_dengan_pass(node.blok_if, level + 1)
            if node.blok_else:
                self._tulis("else:", level)
                self._gen_blok_dengan_pass(node.blok_else, level + 1)
        elif isinstance(node, WhileNode):
            self._tulis(f"while {self._gen_expr(node.kondisi)}:", level)
            self._gen_blok_dengan_pass(node.blok, level + 1)
        elif isinstance(node, BaliNode):
            if node.ekspresi:
                self._tulis(f"return {self._gen_expr(node.ekspresi)}", level)
            else:
                self._tulis("return", level)
        elif isinstance(node, MandegNode):
            self._tulis("break", level)
        elif isinstance(node, TerusNode):
            self._tulis("continue", level)
        else:
            raise GeneratorError(f"jenis statement tidak dikenali: '{type(node).__name__}'")

    def _gen_expr(self, node):
        if isinstance(node, NumberNode):
            return repr(node.value)
        if isinstance(node, StringNode):
            return repr(node.value)
        if isinstance(node, BooleanNode):
            return "True" if node.nilai else "False"
        if isinstance(node, IdentifierNode):
            return node.nama
        if isinstance(node, TampaNode):
            return f"input({node.prompt!r})" if node.prompt else "input()"
        if isinstance(node, BinaryOpNode):
            kiri  = self._gen_expr(node.kiri)
            kanan = self._gen_expr(node.kanan)
            return f"({kiri} {node.operator} {kanan})"
        raise GeneratorError(f"jenis ekspresi tidak dikenali: '{type(node).__name__}'")

    def simpan(self, kode_python, nama_file="output.py"):
        header = (
            "# " + "=" * 58 + "\n"
            "# Hasil generate otomatis dari Mini Compiler JawaScript\n"
            "# Jangan diedit manual — edit source .jawa lalu compile ulang\n"
            "# " + "=" * 58 + "\n\n"
        )
        with open(nama_file, "w", encoding="utf-8") as f:
            f.write(header + kode_python + "\n")
        return nama_file