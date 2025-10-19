#!/usr/bin/env python3
"""
Simple C/C++ tokenizer for preparing corpora from GitHub repositories.

Features:
- Clone a GitHub repo (or use a local path)
- Find files with extensions: .c, .cpp, .cc, .cxx, .h, .hpp
- Strip comments and strings (optionally keep strings)
- Tokenize into identifiers, keywords, numbers, operators, punctuation
- Write per-file tokenized output and a combined corpus

This is intentionally lightweight and dependency-free.

Usage:
    python tokenize_repo.py --repo <git_url_or_local_path> --outdir /path/to/out

"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CPP_EXTS = {'.c', '.cpp', '.cc', '.cxx', '.h', '.hpp', '.hh'}

# A simple regex-based tokenizer. Not perfect but useful for corpus creation.
# We'll follow a longest-match approach using regex alternation.
TOKEN_SPEC = [
    ('WHITESPACE', r"\s+"),
    ('COMMENT', r"//.*|/\*(?:.|\n)*?\*/"),
    ('STRING', r'"(?:\\.|[^"\\])*"'),
    ('CHAR', r"'(?:\\.|[^'\\])+'"),
    ('NUMBER', r"\b\d+(?:\.\d+)?(?:[eE][+-]?\d+)?\b"),
    ('IDENT', r"\b[_A-Za-z][_A-Za-z0-9]*\b"),
    ('OP', r"<<=|>>=|->|==|!=|<=|>=|\+\+|--|&&|\|\||<<|>>|\+=|-=|\*=|/=|%=|&=|\|=|\^=|::"),
    ('SYMBOL', r"[~!%^&*()\-+=\[\]{}|;:,<>./?]"),
]
TOKEN_RE = re.compile('|'.join('(?P<%s>%s)' % pair for pair in TOKEN_SPEC), re.MULTILINE)

CPP_KEYWORDS = set('''alignas alignof and and_eq asm auto bitand bitor bool break case catch char char16_t char32_t class compl const constexpr const_cast continue decltype default delete do double dynamic_cast else enum explicit export extern false float for friend goto if inline int long mutable namespace new noexcept not not_eq nullptr operator or or_eq private protected public register reinterpret_cast return short signed sizeof static static_assert static_cast struct switch template this thread_local throw true try typedef typeid typename union unsigned using virtual void volatile wchar_t while xor xor_eq'''.split())


def clone_repo(repo: str, tmpdir: Path) -> Path:
    """Clone the repo if repo looks like a URL, else return the path as Path."""
    if re.match(r'https?://', repo) or repo.endswith('.git'):
        dest = tmpdir / 'repo'
        print(f'Cloning {repo} into {dest}...')
        subprocess.check_call(['git', 'clone', '--depth', '1', repo, str(dest)])
        return dest
    else:
        p = Path(repo).expanduser().resolve()
        if not p.exists():
            raise FileNotFoundError(f'Local path {p} does not exist')
        return p


def find_cpp_files(root: Path):
    for p in root.rglob('*'):
        if p.is_file() and p.suffix.lower() in CPP_EXTS:
            yield p


def tokenize_code(code: str, keep_strings: bool = False):
    tokens = []
    for m in TOKEN_RE.finditer(code):
        kind = m.lastgroup
        val = m.group(0)
        if kind == 'WHITESPACE' or kind == 'COMMENT':
            continue
        if kind == 'STRING' or kind == 'CHAR':
            if keep_strings:
                tokens.append(val)
            else:
                tokens.append('<STR>')
        elif kind == 'IDENT':
            if val in CPP_KEYWORDS:
                tokens.append(val)
            else:
                tokens.append('<ID>')
        else:
            tokens.append(val)
    return tokens


def process_repo(repo: str, outdir: Path, keep_strings: bool = False):
    tmpdir = Path(tempfile.mkdtemp(prefix='tokenize_repo_'))
    cloned = None
    try:
        root = clone_repo(repo, tmpdir)
        cloned = root if root.is_dir() and root.parent == tmpdir else None
        outdir.mkdir(parents=True, exist_ok=True)
        corpus_lines = []
        for p in find_cpp_files(root):
            try:
                txt = p.read_text(encoding='utf-8')
            except Exception:
                try:
                    txt = p.read_text(encoding='latin-1')
                except Exception as e:
                    print(f'Failed to read {p}: {e}', file=sys.stderr)
                    continue
            toks = tokenize_code(txt, keep_strings=keep_strings)
            if not toks:
                continue
            rel = p.relative_to(root)
            out_file = outdir / (str(rel).replace(os.sep, '_') + '.tok')
            out_file.parent.mkdir(parents=True, exist_ok=True)
            out_file.write_text(' '.join(toks), encoding='utf-8')
            corpus_lines.append(' '.join(toks))
        # write combined corpus
        corpus_path = outdir / 'corpus.txt'
        corpus_path.write_text('\n'.join(corpus_lines), encoding='utf-8')
        print(f'Wrote {len(corpus_lines)} tokenized files. Corpus at {corpus_path}')
    finally:
        if cloned:
            shutil.rmtree(tmpdir, ignore_errors=True)


def main(argv=None):
    p = argparse.ArgumentParser(description='Tokenize C/C++ code from a GitHub repo for ML training.')
    p.add_argument('--repo', '-r', required=True, help='GitHub HTTPS URL or local path')
    p.add_argument('--outdir', '-o', required=True, help='Output directory')
    p.add_argument('--keep-strings', action='store_true', help='Keep string/char literals verbatim')
    args = p.parse_args(argv)
    process_repo(args.repo, Path(args.outdir), keep_strings=args.keep_strings)


if __name__ == '__main__':
    main()
