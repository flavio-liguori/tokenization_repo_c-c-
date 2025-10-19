import tempfile
from pathlib import Path
from tokenize_repo import tokenize_code


def test_tokenize_simple():
    code = 'int add(int a, int b) { return a + b; }'
    toks = tokenize_code(code)
    # expect keywords and symbols; identifiers replaced with <ID>
    assert 'int' in toks
    assert '<ID>' in toks
    assert '+' in toks


def test_strings_replaced():
    code = 'const char* s = "hello";'
    toks = tokenize_code(code, keep_strings=False)
    assert '<STR>' in toks


def test_strings_kept():
    code = 'const char* s = "hello";'
    toks = tokenize_code(code, keep_strings=True)
    assert '"hello"' in toks
