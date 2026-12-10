"""Busca palabras comunes del español que hayan quedado en las páginas en inglés, y muestra las rutas."""
import re, glob

SKIP = re.compile(r'Lyro|Anfibia|Comida|recetario|Historias|Punto|español')
WORDS = re.compile(r'\b(de|del|la|las|los|el|y|con|para|que|una|un|en|por|sin|al)\b')
for f in sorted(glob.glob('en/*.html')):
    s = open(f, encoding='utf-8').read()
    body = re.sub(r'<!--.*?-->', '', s[s.index('<body'):], flags=re.S)
    texts = re.findall(r'>([^<>]+)<', body) + re.findall(r'(?:alt|aria-label|data-label|title)="([^"]+)"', body)
    hits = [t.strip() for t in texts if WORDS.search(t) and not SKIP.search(t)]
    print(f, hits or 'ok')

s = open('en/molecular.html', encoding='utf-8').read()
print(sorted(set(re.findall(r'(?:src|href|poster)="([^"]+)"', s)))[:30])
