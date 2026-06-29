
from design import JawaParserError
from jawa_lexer import Lexer, Token, TipeToken, tampilkan_tokens


class ParseNode:
    def __init__(self, jenis, nilai=None, baris=None):
        self.jenis    = jenis
        self.nilai    = nilai
        self.baris    = baris
        self.children = []

    def add_child(self, node):
        if node is not None:
            self.children.append(node)
        return node

    def __repr__(self):
        if self.nilai is not None:
            return f"ParseNode({self.jenis}: {self.nilai})"
        return f"ParseNode({self.jenis})"



class Parser:
    OPERATOR_PERBANDINGAN = {"==", "!=", ">", "<", ">=", "<="}

    def __init__(self, tokens):
        self.tokens = tokens
        self.posisi = 0

    def token_sekarang(self):
        return self.tokens[self.posisi]

    def lihat_depan(self, jarak=1):
        idx = self.posisi + jarak
        if idx >= len(self.tokens):
            return self.tokens[-1]
        return self.tokens[idx]

    def maju(self):
        token = self.token_sekarang()
        if token.jenis != TipeToken.EOF:
            self.posisi += 1
        return token

    def cocok(self, jenis, nilai=None):
        token = self.token_sekarang()
        if token.jenis != jenis:
            return False
        if nilai is not None and token.nilai != nilai:
            return False
        return True

    def lewati_newline(self):
        while self.cocok(TipeToken.NEWLINE):
            self.maju()

    def harapkan(self, jenis, nilai=None, pesan_error=None):
        self.lewati_newline()
        token = self.token_sekarang()
        if self.cocok(jenis, nilai):
            return self.maju()
        diharapkan = nilai if nilai is not None else jenis
        if pesan_error is None:
            pesan_error = f"diharapkan '{diharapkan}', ditemukan '{token.nilai}' ({token.jenis})"
        raise JawaParserError(pesan_error, token.baris, token.kolom)

    def parse(self):
        root = ParseNode("PROGRAM")
        self.lewati_newline()
        while not self.cocok(TipeToken.EOF):
            root.add_child(self.statement())
            self.lewati_newline()
        return root

    def statement(self):
        self.lewati_newline()
        token = self.token_sekarang()

        if self.cocok(TipeToken.KEYWORD, "yen"):
            return self.if_stmt()
        if self.cocok(TipeToken.KEYWORD, "nalika"):
            return self.while_stmt()
        if self.cocok(TipeToken.KEYWORD, "tulis"):
            return self.print_stmt()
        if self.cocok(TipeToken.KEYWORD, "bali"):
            return self.bali_stmt()
        if self.cocok(TipeToken.KEYWORD, "mandeg"):
            tok = self.maju()
            return ParseNode("MANDEG_STMT", baris=tok.baris)
        if self.cocok(TipeToken.KEYWORD, "terus"):
            tok = self.maju()
            return ParseNode("TERUS_STMT", baris=tok.baris)
        if self.cocok(TipeToken.KEYWORD, "variabel"):
            return self.assignment(dengan_keyword_variabel=True)
        if self.cocok(TipeToken.IDENTIFIER):
            return self.assignment()

        raise JawaParserError(
            f"statement tidak dikenali: '{token.nilai}' ({token.jenis})",
            token.baris, token.kolom
        )

    def assignment(self, dengan_keyword_variabel=False):
        baris_awal = self.token_sekarang().baris
        node = ParseNode("ASSIGNMENT", baris=baris_awal)
        if dengan_keyword_variabel:
            kw = self.harapkan(TipeToken.KEYWORD, "variabel")
            node.add_child(ParseNode("KEYWORD", kw.nilai))
        id_token = self.harapkan(TipeToken.IDENTIFIER, pesan_error="diharapkan nama variabel")
        node.add_child(ParseNode("IDENTIFIER", id_token.nilai))
        self.harapkan(TipeToken.OPERATOR, "=", pesan_error="diharapkan '=' pada assignment")
        node.add_child(self.expr())
        return node

    def if_stmt(self):
        node = ParseNode("IF_STMT", baris=self.token_sekarang().baris)
        self.harapkan(TipeToken.KEYWORD, "yen")
        node.add_child(self.condition())
        node.add_child(self.blok_statement())
        self.lewati_newline()
        if self.cocok(TipeToken.KEYWORD, "yen") and self.lihat_depan().nilai == "ora":
            self.maju()
            self.harapkan(TipeToken.KEYWORD, "ora")
            else_node = ParseNode("ELSE_STMT")
            else_node.add_child(self.blok_statement())
            node.add_child(else_node)
        return node

    def while_stmt(self):
        node = ParseNode("WHILE_STMT", baris=self.token_sekarang().baris)
        self.harapkan(TipeToken.KEYWORD, "nalika")
        node.add_child(self.condition())
        node.add_child(self.blok_statement())
        return node

    def print_stmt(self):
        node = ParseNode("PRINT_STMT", baris=self.token_sekarang().baris)
        self.harapkan(TipeToken.KEYWORD, "tulis")
        self.harapkan(TipeToken.DELIMITER, "(", pesan_error="diharapkan '(' setelah 'tulis'")
        node.add_child(self.expr())
        self.harapkan(TipeToken.DELIMITER, ")", pesan_error="diharapkan ')' untuk menutup 'tulis('")
        return node

    def bali_stmt(self):
        node = ParseNode("BALI_STMT", baris=self.token_sekarang().baris)
        self.harapkan(TipeToken.KEYWORD, "bali")
        if not (self.cocok(TipeToken.DELIMITER, "}") or self.cocok(TipeToken.EOF) or self.cocok(TipeToken.NEWLINE)):
            node.add_child(self.expr())
        return node

    def blok_statement(self):
        node = ParseNode("BLOCK")
        self.lewati_newline()
        self.harapkan(TipeToken.DELIMITER, "{", pesan_error="diharapkan '{' untuk membuka blok")
        self.lewati_newline()
        while not self.cocok(TipeToken.DELIMITER, "}"):
            if self.cocok(TipeToken.EOF):
                raise JawaParserError("blok '{' tidak pernah ditutup dengan '}'")
            node.add_child(self.statement())
            self.lewati_newline()
        self.harapkan(TipeToken.DELIMITER, "}", pesan_error="diharapkan '}' untuk menutup blok")
        return node

    def condition(self):
        node = ParseNode("CONDITION")
        node.add_child(self.expr())
        token = self.token_sekarang()
        if token.jenis == TipeToken.OPERATOR and token.nilai in self.OPERATOR_PERBANDINGAN:
            op_token = self.maju()
            node.add_child(ParseNode("COMP_OP", op_token.nilai))
            node.add_child(self.expr())
        return node

    def expr(self):
        node = self.term()
        while self.cocok(TipeToken.OPERATOR, "+") or self.cocok(TipeToken.OPERATOR, "-"):
            op_token = self.maju()
            binop = ParseNode("BINOP", op_token.nilai, baris=op_token.baris)
            binop.add_child(node)
            binop.add_child(self.term())
            node = binop
        return node

    def term(self):
        node = self.factor()
        while self.cocok(TipeToken.OPERATOR, "*") or self.cocok(TipeToken.OPERATOR, "/"):
            op_token = self.maju()
            binop = ParseNode("BINOP", op_token.nilai, baris=op_token.baris)
            binop.add_child(node)
            binop.add_child(self.factor())
            node = binop
        return node

    def factor(self):
        token = self.token_sekarang()
        if self.cocok(TipeToken.NUMBER):
            self.maju()
            return ParseNode("NUMBER", token.nilai, baris=token.baris)
        if self.cocok(TipeToken.STRING):
            self.maju()
            return ParseNode("STRING", token.nilai, baris=token.baris)
        if self.cocok(TipeToken.KEYWORD, "tampa"):
            return self.tampa_call()
        if self.cocok(TipeToken.IDENTIFIER):
            self.maju()
            return ParseNode("IDENTIFIER", token.nilai, baris=token.baris)
        if self.cocok(TipeToken.DELIMITER, "("):
            self.maju()
            node = self.expr()
            self.harapkan(TipeToken.DELIMITER, ")", pesan_error="diharapkan ')' penutup")
            return node
        raise JawaParserError(
            f"ekspresi tidak valid: '{token.nilai}' ({token.jenis})",
            token.baris, token.kolom
        )

    def tampa_call(self):
        token_tampa = self.token_sekarang()
        self.harapkan(TipeToken.KEYWORD, "tampa")
        self.harapkan(TipeToken.DELIMITER, "(", pesan_error="diharapkan '(' setelah 'tampa'")
        node = ParseNode("TAMPA_CALL", baris=token_tampa.baris)
        if self.cocok(TipeToken.STRING):
            prompt_token = self.maju()
            node.add_child(ParseNode("STRING", prompt_token.nilai, baris=prompt_token.baris))
        self.harapkan(TipeToken.DELIMITER, ")", pesan_error="diharapkan ')' penutup 'tampa('")
        return node



def cetak_parse_tree(node, prefix="", is_last=True):
    connector = "└── " if is_last else "├── "
    print(prefix + connector + repr(node))
    new_prefix = prefix + ("    " if is_last else "│   ")
    for i, child in enumerate(node.children):
        cetak_parse_tree(child, new_prefix, i == len(node.children) - 1)

if __name__ == "__main__":
    contoh = 'x = 10\ntulis(x + 5)\nyen x > 0 {\n    tulis("positif")\n}'
    tokens = Lexer(contoh).tokenisasi()
    parse_tree = Parser(tokens).parse()
    print("PARSE TREE:")
    cetak_parse_tree(parse_tree)