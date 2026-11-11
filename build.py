#!/usr/bin/env python3
"""Builds Origin Dex from src/.

  python3 build.py web   -> dist/origin-dex.html  (+ static files beside it)  the claude.ai web version
  python3 build.py app   -> www/                                                what the Android app ships

Edit src/head.html (styles), src/body.html (markup + script) or src/data/dexdata.json, then rebuild.
"""
import json, os, re, shutil, sys, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
def read(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()

def page(head, body):
    data = read('src/data/dexdata.json').replace('</', '<\\/')
    return head + body.replace('__DATA__', data)

def copy_static(dst):
    for f in ('reg.webp', 'shiny.webp', 'route119.png', 'route119.json', 'coronet_lake.webp', 'sinnoh_map.png'): shutil.copy(os.path.join(ROOT, 'static', f), dst)
    os.makedirs(os.path.join(dst, 'enc'), exist_ok=True)
    for f in glob.glob(os.path.join(ROOT, 'static', 'enc', '*.json')): shutil.copy(f, os.path.join(dst, 'enc'))

FONTS = [('pixelify-sans', 'Pixelify Sans', ['500', '700']), ('atkinson-hyperlegible', 'Atkinson Hyperlegible', ['400', '700']),
         ('jetbrains-mono', 'JetBrains Mono', ['500', '700'])]
def local_fonts(dst):
    """Copies the @fontsource woff2 files (installed by npm on the build server) so the app works offline."""
    css, fdir = [], os.path.join(dst, 'fonts'); os.makedirs(fdir, exist_ok=True)
    for pkg, fam, weights in FONTS:
        for w in weights:
            hits = sorted(glob.glob(os.path.join(ROOT, 'node_modules', '@fontsource', pkg, 'files', f'{pkg}-latin-{w}-normal.woff2')))
            if not hits: continue
            name = os.path.basename(hits[0]); shutil.copy(hits[0], fdir)
            css.append(f"@font-face{{font-family:'{fam}';font-style:normal;font-weight:{w};font-display:swap;src:url(fonts/{name}) format('woff2')}}")
    return '\n'.join(css)

def build_web():
    out = os.path.join(ROOT, 'dist'); os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'origin-dex.html'), 'w', encoding='utf-8').write(page(read('src/head.html'), read('src/body.html')))
    copy_static(out); print('web ->', out)

def build_app():
    out = os.path.join(ROOT, 'www'); shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    head = read('src/head.html')
    css = local_fonts(out)
    head = re.sub(r'<link rel="preconnect"[^>]*>\s*<link rel="stylesheet" href="https://fonts.googleapis.com[^>]*>',
                  f'<style>{css}</style>' if css else '', head)
    doc = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
           '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
           '<meta name="theme-color" content="#11151B">' + head.replace('<meta charset="utf-8">', '') +
           '<style>body{margin:0;padding-top:env(safe-area-inset-top);padding-bottom:env(safe-area-inset-bottom)}</style>'
           '</head><body>' + page('', read('src/body.html')) + '</body></html>')
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(doc)
    copy_static(out); print('app ->', out, '(local fonts)' if css else '(no local fonts found; system fonts)')

if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'web'
    {'web': build_web, 'app': build_app}[what]()
