"""Re-inline references/tokens.css into assets/starter.html after editing tokens.css.

The starter's <style> block starts with tokens.css verbatim, followed by the page styles (marker below).
Usage: python -I scripts/sync_tokens.py   (paths are resolved from this file; run it from anywhere)
"""
import pathlib
import sys

SKILL = pathlib.Path(__file__).resolve().parent.parent
TOKENS = SKILL / 'references' / 'tokens.css'
STARTER = SKILL / 'assets' / 'starter.html'
START, END = '<style>\n', '\n/* ---------- Page:'

tokens = TOKENS.read_text(encoding='utf-8')
html = STARTER.read_text(encoding='utf-8')
try:
    a = html.index(START) + len(START)
    b = html.index(END, a)
except ValueError:
    sys.exit('starter.html: cannot find the <style> start or the "/* ---------- Page:" marker; not changed')

if html[a:b] == tokens:
    print('starter.html already matches tokens.css')
else:
    STARTER.write_text(html[:a] + tokens + html[b:], encoding='utf-8', newline='\n')
    print('starter.html updated from tokens.css; now run: node scripts/verify_starter.cjs <outdir>')
