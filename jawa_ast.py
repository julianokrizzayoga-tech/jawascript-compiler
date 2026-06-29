
from jawa_lexer import Lexer
from jawa_parser import Parser, ParseNode, cetak_parse_tree


class ASTError(Exception):
    def __init__(self, pesan):
        super().__init__(f"ERROR AST: {pesan}")


class ASTNode:
    def __init__(self, baris=None):
        self.baris = baris
    def __repr__(self):
        return f"{self.__class__.__name__}()"

class NumberNode(ASTNode):
    def __init__(self, nilai, baris=None):
        super().__init__(baris)
        self.value = float(nilai) if "." in str(nilai) else int(nilai)
        self.nilai = self.value
    def __repr__(self):
        return f"NumberNode({self.value})"

class StringNode(ASTNode):
    def __init__(self, nilai, baris=None):
        super().__init__(baris)
        self.value = nilai
        self.nilai = nilai
    def __repr__(self):
        return f"StringNode({self.value!r})"

class BooleanNode(ASTNode):
    def __init__(self, nilai, baris=None):
        super().__init__(baris)
        self.nilai = True if nilai == "bener" else False
        self.value = self.nilai
    def __repr__(self):
        return f"BooleanNode({'bener' if self.nilai else 'salah'})"

class IdentifierNode(ASTNode):
    def __init__(self, nama, baris=None):
        super().__init__(baris)
        self.nama = nama
    def __repr__(self):
        return f"IdentifierNode({self.nama})"

class BinaryOpNode(ASTNode):
    def __init__(self, operator, kiri, kanan, baris=None):
        super().__init__(baris)
        self.operator = operator
        self.kiri  = kiri
        self.kanan = kanan
    def __repr__(self):
        return f"BinaryOpNode({self.operator})"

class UnaryOpNode(ASTNode):
    def __init__(self, operator, operand, baris=None):
        super().__init__(baris)
        self.operator = operator
        self.operand  = operand
    def __repr__(self):
        return f"UnaryOpNode({self.operator})"

class AssignNode(ASTNode):
    def __init__(self, nama, ekspresi, baris=None):
        super().__init__(baris)
        self.nama     = nama
        self.ekspresi = ekspresi
    def __repr__(self):
        return f"AssignNode({self.nama})"

class PrintNode(ASTNode):
    def __init__(self, ekspresi, baris=None):
        super().__init__(baris)
        self.ekspresi = ekspresi
    def __repr__(self):
        return "PrintNode()"

class IfNode(ASTNode):
    def __init__(self, kondisi, blok_if, blok_else=None, baris=None):
        super().__init__(baris)
        self.kondisi   = kondisi
        self.blok_if   = blok_if
        self.blok_else = blok_else
        # alias agar semantic.py tetap jalan
        self.blok_yen    = blok_if
        self.blok_liyane = blok_else
    def __repr__(self):
        return "IfNode()"

class WhileNode(ASTNode):
    def __init__(self, kondisi, blok, baris=None):
        super().__init__(baris)
        self.kondisi = kondisi
        self.blok    = blok
    def __repr__(self):
        return "WhileNode()"

class BaliNode(ASTNode):
    def __init__(self, ekspresi=None, baris=None):
        super().__init__(baris)
        self.ekspresi = ekspresi
    def __repr__(self):
        return "BaliNode()"

class MandegNode(ASTNode):
    def __repr__(self):
        return "MandegNode()"

class TerusNode(ASTNode):
    def __repr__(self):
        return "TerusNode()"

class TampaNode(ASTNode):
    def __init__(self, prompt=None, baris=None):
        super().__init__(baris)
        self.prompt = prompt
    def __repr__(self):
        return f"TampaNode(prompt={self.prompt!r})"

class ProgramNode(ASTNode):
    def __init__(self, statements):
        super().__init__()
        self.statements = statements
        self.children   = list(statements)
    def __repr__(self):
        return "ProgramNode()"

class ASTBuilder:
    def bangun(self, parse_tree_root):
        if parse_tree_root.jenis != "PROGRAM":
            raise ASTError(f"root harus 'PROGRAM', ditemukan '{parse_tree_root.jenis}'")
        stmts = self._bangun_daftar(parse_tree_root.children)
        return ProgramNode(stmts)

    def _bangun_daftar(self, daftar_node):
        return [self._bangun_statement(n) for n in daftar_node]

    def _bangun_statement(self, node):
        peta = {
            "ASSIGNMENT":  self._bangun_assignment,
            "IF_STMT":     self._bangun_if,
            "WHILE_STMT":  self._bangun_while,
            "PRINT_STMT":  self._bangun_print,
            "BALI_STMT":   self._bangun_bali,
            "MANDEG_STMT": lambda n: MandegNode(baris=n.baris),
            "TERUS_STMT":  lambda n: TerusNode(baris=n.baris),
        }
        method = peta.get(node.jenis)
        if method is None:
            raise ASTError(f"jenis statement tidak dikenali: '{node.jenis}'")
        return method(node)

    def _bangun_assignment(self, node):
        children = [c for c in node.children if c.jenis != "KEYWORD"]
        nama = children[0].nilai
        ekspresi = self._bangun_ekspresi(children[1])
        return AssignNode(nama, ekspresi, baris=node.baris)

    def _bangun_if(self, node):
        kondisi   = self._bangun_kondisi(node.children[0])
        blok_if   = self._bangun_daftar(node.children[1].children)
        blok_else = None
        if len(node.children) > 2:
            blok_else = self._bangun_daftar(node.children[2].children[0].children)
        return IfNode(kondisi, blok_if, blok_else, baris=node.baris)

    def _bangun_while(self, node):
        kondisi = self._bangun_kondisi(node.children[0])
        blok    = self._bangun_daftar(node.children[1].children)
        return WhileNode(kondisi, blok, baris=node.baris)

    def _bangun_print(self, node):
        return PrintNode(self._bangun_ekspresi(node.children[0]), baris=node.baris)

    def _bangun_bali(self, node):
        ekspresi = self._bangun_ekspresi(node.children[0]) if node.children else None
        return BaliNode(ekspresi, baris=node.baris)

    def _bangun_kondisi(self, node):
        if len(node.children) == 1:
            return self._bangun_ekspresi(node.children[0])
        kiri, op, kanan = node.children
        return BinaryOpNode(op.nilai, self._bangun_ekspresi(kiri),
                            self._bangun_ekspresi(kanan), baris=node.baris)

    def _bangun_ekspresi(self, node):
        if node.jenis == "NUMBER":
            return NumberNode(node.nilai, baris=node.baris)
        if node.jenis == "STRING":
            return StringNode(node.nilai, baris=node.baris)
        if node.jenis == "IDENTIFIER":
            return IdentifierNode(node.nilai, baris=node.baris)
        if node.jenis == "BINOP":
            kiri  = self._bangun_ekspresi(node.children[0])
            kanan = self._bangun_ekspresi(node.children[1])
            return BinaryOpNode(node.nilai, kiri, kanan, baris=node.baris)
        if node.jenis == "TAMPA_CALL":
            prompt = node.children[0].nilai if node.children else None
            return TampaNode(prompt, baris=node.baris)
        raise ASTError(f"jenis ekspresi tidak dikenali: '{node.jenis}'")



def cetak_ast(node, prefix="", is_last=True):
    if isinstance(node, list):
        for i, item in enumerate(node):
            cetak_ast(item, prefix, i == len(node) - 1)
        return
    if isinstance(node, ProgramNode):
        print("ProgramNode()")
        for i, stmt in enumerate(node.statements):
            cetak_ast(stmt, "", i == len(node.statements) - 1)
        return

    connector = "└── " if is_last else "├── "
    print(prefix + connector + repr(node))
    new_prefix = prefix + ("    " if is_last else "│   ")

    bagian = []
    if isinstance(node, BinaryOpNode):
        bagian = [("kiri", node.kiri), ("kanan", node.kanan)]
    elif isinstance(node, AssignNode):
        bagian = [("nilai", node.ekspresi)]
    elif isinstance(node, PrintNode):
        bagian = [("ekspresi", node.ekspresi)]
    elif isinstance(node, BaliNode) and node.ekspresi:
        bagian = [("ekspresi", node.ekspresi)]
    elif isinstance(node, IfNode):
        bagian = [("kondisi", node.kondisi), ("blok_if", node.blok_if)]
        if node.blok_else:
            bagian.append(("blok_else", node.blok_else))
    elif isinstance(node, WhileNode):
        bagian = [("kondisi", node.kondisi), ("blok", node.blok)]

    for i, (label, isi) in enumerate(bagian):
        last = i == len(bagian) - 1
        print(new_prefix + ("└── " if last else "├── ") + f"[{label}]")
        sub = new_prefix + ("    " if last else "│   ")
        if isinstance(isi, list):
            for j, item in enumerate(isi):
                cetak_ast(item, sub, j == len(isi) - 1)
        else:
            cetak_ast(isi, sub, True)

if __name__ == "__main__":
    contoh = 'x = 10\ntulis(x + 5)\nyen x > 0 {\n    tulis("positif")\n}'
    tokens = Lexer(contoh).tokenisasi()
    parse_tree = Parser(tokens).parse()
    ast = ASTBuilder().bangun(parse_tree)
    print("AST:")
    cetak_ast(ast)