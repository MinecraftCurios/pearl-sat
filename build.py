"""Expand the original archive, keep lesson packs lazy, add the web downloads page."""
from pathlib import Path
from packages import unpack, HERE
import json, re, shutil, sys, hashlib

def build(archive, public):
    public.mkdir(parents=True, exist_ok=True)
    unpack(archive, public)
    (public/'Readme.txt').unlink()
    index=public/'index.html'
    src=index.read_text()
    def switch(before,after):
        nonlocal src
        if src.count(before)!=1: raise ValueError(before)
        src=src.replace(before,after)
    switch('</head>','''<link rel="manifest" href="./app.webmanifest">
<meta name="description" content="Study 3,744 SAT vocabulary entries in 188 short classes, with recorded examples, archive quizzes and timed practice tests.">
</head>''')
    switch('<small>Pearl &nbsp;·&nbsp; SAT Vocabulary</small>','''<small>Pearl &nbsp;·&nbsp; <a href="downloads/">Downloads &amp; setup</a></small>''')
    switch('onclick="exportPage()" aria-label="Download HTML" title="Download HTML"', 'onclick="openDownloads()" aria-label="Downloads and setup" title="Downloads and setup"')
    switch('<span>Download HTML</span>', '<span>Downloads</span>')
    switch('function htmlButton(){','''function openDownloads(){
 modal('Downloads',`<div class="stack">
 <p>Study here in your browser or take Pearl with you.</p>
 <a class="btn" style="text-decoration:none;display:flex;align-items:center;justify-content:center;gap:8px" href="downloads/" target="_blank" rel="noopener">${ic('downloadPearl')} Device downloads &amp; setup</a>
 <small>Mac, Windows and iPhone ZIPs · Android web app · Offline lessons</small>
 <button class="outline" onclick="exportPage()">Download HTML</button>
 <button class="outline" onclick="backup()">Export backup</button>
 <small>Your study history stays in this browser. Use a backup to move it to another device.</small></div>`)
}
function htmlButton(){''')
    switch('Open the entire Pearl ZIP to use recordings.', 'This recording is unavailable. Reconnect and try again.')
    switch('Import the entire ZIP to use the voice recordings.', 'Reconnect to load this recording, then tap the speaker.')
    switch('Keep the whole ZIP together to export a copy.', 'Reconnect and try again to download the complete HTML.')
    switch('the 38 index pages you supplied','the 38 vocabulary lists')
    switch('</script>\n</body></html>','''</script>
<script src="register.js"></script></body></html>''')
    index.write_text(src)
    # Reuse Pearl's small custom Roman font faces. The bundled license text stays in the app.
    faces=re.findall(r'@font-face\{font-family:Tide;[^}]+}',src)
    assert len(faces)==2
    (public/'tide.css').write_text('\n'.join(faces))
    for name in ['pearl-192.png','pearl-512.png','app.webmanifest','register.js']:
        shutil.copyfile(HERE/name,public/name)
    folder=public/'downloads'
    folder.mkdir(exist_ok=True)
    for name in ('downloads.html','downloads.js','downloads.css'):
        shutil.copyfile(HERE/name,folder/('index.html' if name=='downloads.html' else name))
    packlist=['./','downloads/']+[str(f.relative_to(public)) for f in sorted(public.rglob('*'))
        if f.is_file() and f.name not in ['sw.js','offline.json','index.html']]
    assert len([n for n in packlist if n.startswith('media/')])==234
    seed=hashlib.sha256()
    for name in packlist:
        f=public/name
        seed.update((f/'index.html' if f.is_dir() else f).read_bytes())
    seed.update((HERE/'sw.js').read_bytes())
    cache='pearl-sat-'+seed.hexdigest()[:13]
    (public/'offline.json').write_text(json.dumps(dict(cache=cache,files=packlist+['offline.json'])))
    (public/'sw.js').write_text((HERE/'sw.js').read_text().replace('@CACHE@',cache))
    print(len(packlist),'files ready for GitHub Pages',cache)
if __name__=='__main__':
    build(Path(sys.argv[1]),Path(sys.argv[2]))
