#!/usr/bin/env python3
"""Baut aus app.html die App im Hauptordner (läuft offline, speichert nur auf dem Gerät)."""
import hashlib, json, pathlib, re
here = pathlib.Path(__file__).resolve().parent
out = here.parent
s = (here / "app.html").read_text()

def swap(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)

swap('<html lang="de">', '<html lang="de" data-solo>')
s, n = re.subn(r'<meta name="claude:search"[^>]*>\n', '', s); assert n == 1
swap('content="width=device-width,initial-scale=1"', 'content="width=device-width,initial-scale=1,viewport-fit=cover"')
s, n = re.subn(r'<link rel="stylesheet" href="https://fonts[^>]*>', '''<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Training">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="theme-color" content="#ffd000" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#dcb100" media="(prefers-color-scheme: dark)">
<link rel="manifest" href="./manifest.webmanifest">
<link rel="apple-touch-icon" href="./symbol-180.png">
<link rel="icon" href="./symbol-192.png">''', s); assert n == 1
faces = "".join(f'@font-face{{font-family:"{fam}";font-weight:{w};font-display:swap;src:url(./{f}-{w}.woff2) format("woff2")}}\n'
                for fam, f, ws in (("Barlow", "barlow", (400, 500, 600)), ("Barlow Condensed", "barlow-condensed", (600, 700))) for w in ws)
swap("<style>\n", "<style>\n" + faces)
swap("</style>", """#app{padding-top:env(safe-area-inset-top,0px);background:var(--band)}#view{background:var(--bg)}
dialog.full{padding-top:env(safe-area-inset-top,0px)}.sh{padding-bottom:calc(16px + env(safe-area-inset-bottom,0px))}
body{-webkit-user-select:none;user-select:none}input,textarea{-webkit-user-select:text;user-select:text}
</style>""")
s, n = re.subn(r'<claude-share></claude-share>', '', s); assert n >= 1
swap("</body>", """<script>if('serviceWorker'in navigator)navigator.serviceWorker.register('./sw.js').catch(()=>{});</script>
</body>""")
(out / "index.html").write_text(s)
(out / "manifest.webmanifest").write_text(json.dumps({
    "name": "Trainingstagebuch", "short_name": "Training", "lang": "de", "start_url": "./", "scope": "./", "id": "./",
    "display": "standalone", "orientation": "portrait", "background_color": "#ffd000", "theme_color": "#ffd000",
    "icons": [{"src": f"./symbol-{n}.png", "sizes": f"{n}x{n}", "type": "image/png", "purpose": p} for n in (192, 512) for p in ("any", "maskable")]},
    ensure_ascii=False, indent=1))
files = sorted(f.name for f in out.iterdir() if f.suffix in (".html", ".png", ".woff2", ".webmanifest"))
ver = hashlib.sha256(b"".join((out / f).read_bytes() for f in files)).hexdigest()[:10]
(out / "sw.js").write_text(f"""// Hält die App offline bereit: sofort aus dem Zwischenspeicher, neue Fassung im Hintergrund, aktiv ab dem nächsten Start.
const NAME = 'training-{ver}';
const FILES = {json.dumps(['./'] + ['./' + f for f in files])};
self.addEventListener('install', e => e.waitUntil(caches.open(NAME).then(c => c.addAll(FILES.map(f => new Request(f, {{cache: 'reload'}})))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('training-') && k !== NAME).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {{
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.open(NAME).then(c => c.match(e.request, {{ignoreSearch: true}})).then(r => r || fetch(e.request)));
}});
""")
print("gebaut:", ver, len(files), "Dateien")
