C/C++ Tokenizer

This small tool tokenizes C/C++ code from a GitHub repository (or local path) into a simple token stream suitable for ML corpus preparation.

Usage

1. Ensure `git` is installed if you plan to pass a remote repo URL. Local paths are also supported.

2. Run the script:

    python tokenize_repo.py --repo https://github.com/owner/repo.git --outdir ./out

Examples:

- Tokenize a remote GitHub repo (shallow clone):

    python tokenize_repo.py -r https://github.com/owner/repo.git -o ./out

- Tokenize a local folder containing C/C++ sources:

    python tokenize_repo.py -r /home/me/projects/mycpp -o ./out

Options:

- `--keep-strings`: keep string and char literals verbatim; otherwise they're replaced with `<STR>`.

Output

- Per-file token files are written to the `outdir`, named by replacing path separators with `_` and adding `.tok`.
- A combined `corpus.txt` is written with one tokenized file per line.

Notes and next steps

- This is a lightweight, regex-based tokenizer. For better results, integrate a real parser (tree-sitter) and apply subword modeling (BPE, SentencePiece).

Security and data notes

- Be careful when cloning untrusted repositories. The script only reads files and does not execute repository code, but you should still run it in a safe environment if the code is untrusted.

Next improvements

- Use tree-sitter for robust parsing and language-aware tokenization.
- Add optional subword encoding (SentencePiece/BPE) to reduce vocabulary size.
- Parallel file processing for large repositories.
