#!/usr/bin/env python3
"""Gera index.html e en.html a partir de modelo.html e dos textos em JSON.
Os textos podem conter HTML. Uso: python3 pagina/gerar.py"""
import json, re
from pathlib import Path
AQUI = Path(__file__).resolve().parent
SITE = 'https://pedrocandeias.github.io/studai/'
PAGINAS = (('pt-PT', 'index.html', 'PT', 'Português'), ('en-GB', 'en.html', 'EN', 'English'))

modelo = (AQUI / 'modelo.html').read_text()
for lingua, ficheiro, _, _ in PAGINAS:
    v = json.loads((AQUI / f'textos.{lingua}.json').read_text())
    v['canonico'] = SITE + ('' if ficheiro == 'index.html' else ficheiro)
    v['idiomas'] = ''.join(
        f'<a href="{"./" if f == "index.html" else f}" lang="{l}" hreflang="{l}" aria-label="{n}"'
        + (' aria-current="page"' if l == lingua else '') + f'>{s}</a>' for l, f, s, n in PAGINAS)
    (AQUI.parent / ficheiro).write_text(re.sub(r'\{\{(\w+)\}\}', lambda m: v[m[1]], modelo))
    print('gerado', ficheiro)
