import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

file_path = sys.argv[1]

with open(file_path, "r", encoding="utf-8") as f:
    kode = f.read()

from main_compiler import jalankan_pipeline
jalankan_pipeline(kode)