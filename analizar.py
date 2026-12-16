import sys, re, glob, os, collections, xml.etree.ElementTree as ET
from html.parser import HTMLParser
tags = collections.Counter(); estilos = collections.Counter(); esquemas = collections.Counter(); meta = collections.Counter(); hijos_nota = collections.Counter()
class P(HTMLParser):
    def handle_starttag(self, t, a):
        tags[t] += 1
        d = dict(a)
        for k in re.findall(r'(--?en-[a-z-]+)\s*:', d.get('style') or ''): estilos[k] += 1
        if t == 'a':
            h = d.get('href') or ''; esquemas[h.split(':',1)[0][:12] if ':' in h else '(relativo)'] += 1
def contar(carpeta):
    n = 0; por = {}
    for f in sorted(glob.glob(os.path.join(carpeta, '**', '*.enex'), recursive=True)):
        c = 0
        for ev, el in ET.iterparse(f, events=('end',)):
            if el.tag == 'note':
                c += 1
                for ch in el: hijos_nota[ch.tag] += 1
                na = el.find('note-attributes')
                if na is not None:
                    for ch in na: meta[ch.tag] += 1
                co = el.find('content')
                if carpeta == 'enex' and co is not None and co.text: P().feed(co.text)
                if carpeta == 'enex':
                    for t in el.findall('task'):
                        for ch in t: meta['task.' + ch.tag] += 1
                el.clear()
        por[os.path.relpath(f, carpeta)] = c; n += c
    return n, por
n1, p1 = contar('enex'); hijos1 = dict(hijos_nota); hijos_nota.clear()
n2, p2 = contar('enex_papelera')
print('notas sin papelera:', n1, '· con papelera:', n2)
print('archivos solo en papelera:', {k: v for k, v in p2.items() if p1.get(k) != v})
print('hijos de <note>:', hijos1)
print('atributos:', dict(meta))
print('etiquetas ENML:', dict(tags.most_common(60)))
print('estilos Evernote:', dict(estilos))
print('enlaces por esquema:', dict(esquemas))
