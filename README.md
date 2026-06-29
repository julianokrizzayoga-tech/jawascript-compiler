JawaScript Compiler 

Compiler bahasa pemrograman berbasis Bahasa Jawa yang dibangun menggunakan Python. JawaScript memungkinkan pengguna menulis kode menggunakan keyword Bahasa Jawa seperti `yen` (if), `nalika` (while), dan `tulis` (print), yang kemudian dikompilasi menjadi kode Python yang dapat dieksekusi.
 Developer
Juliano Krizza Yoga

 Struktur Project
awascript_compiler/

├── design.py           
├── Token_type.py      
├── error_hadler.py    
├── symbol_table.py    
├── jawa_lexer.py      
├── jawa_parser.py      
├── jawa_ast.py         
├── jawa_semantic.py    
├── jawa_optimizer.py   
├── jawa_generator.py  
├── jawa_interpreter.py 
├── main_compiler.py    
├── run_compiler.py     
└── contoh.jawa         

🔑 Keyword Bahasa JawaScript
| Keyword | Artinya |
|---------|---------|
| `yen` | if |
| `yen ora` | else |
| `nalika` | while |
| `tulis` | print |
| `tampa` | input |
| `bali` | return |
| `mandeg` | break |
| `terus` | continue |
| `bener` | true |
| `salah` | false |

 Pipeline Kompilasi

 Kode .jawa

↓
[1] Lexical Analysis   → Token
↓
[2] Syntax Analysis    → Parse Tree
↓
[3] AST Builder        → Abstract Syntax Tree
↓
[4] Semantic Analysis  → Validasi logika
↓
[5] Code Optimization  → Constant Folding + Dead Code Elimination
↓
[6] Code Generation    → Kode Python
↓
[7] Eksekusi           → Output

## 🚀 Cara Menjalankan

 Via Terminal
```bash
python main_compiler.py
```
Pilih menu:
- `1` — Input kode manual
- `2` — Compile contoh program bawaan
- `3` — Compile dari file .jawa
- `4` — Keluar

 Via VS Code Extension
1. Install extension `jawascript-compiler-0.0.1.vsix`
2. Buka file `.jawa`
3. Tekan `Ctrl+Shift+P` → pilih **Compile File .jawa**

 Contoh Program JawaScript

 Tulis("Halo Dunia")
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
}

