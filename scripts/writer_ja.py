"""Write the writer block of ja from CLDR 47 RBNF, with the code of scripts/writer_zh.py.

usage: python scripts/writer_ja.py ja [--check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from writer_zh import write

write(sys.argv[1], "--check" in sys.argv)
