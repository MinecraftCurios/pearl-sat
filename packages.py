"""Produce the Mac and Windows ZIPs from a verified copy of Pearl for iPhone."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo
import hashlib, json, sys, tempfile, shutil

HERE = Path(__file__).resolve().parent
IPHONE = 'a904cac6a5a464a14960bbca78dea8cd9f83e3f542490c7e0bd84c211b07b830'
DESKTOP = '64b5926cc015df24270e2bbbef66728f29b709afd8c0b547ab9303b6359d5100'
MAC = '7883dc517bf17a2eb11a0af8a99866db78f0bde9e8e370c525f60c3bfeea9a15'
SITE = 'https://minecraftcurios.github.io/pearl-sat/'
def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def unpack(zfile, folder):
    if digest(zfile) != IPHONE:
        raise ValueError('Unexpected iPhone archive')
    with ZipFile(zfile) as z:
        if len(z.namelist()) != 237:
            raise ValueError('Incomplete iPhone archive')
        z.extractall(folder)

def desktop(folder, path):
    def pack(name):
        raw=(folder/'media'/(name+'.js')).read_text()
        return json.JSONDecoder().raw_decode(raw.split(',',1)[1])[0]
    script=(folder/'index.html').read_text()
    order=json.JSONDecoder().raw_decode(script.split('const soundGroups=',1)[1])[0]
    if len(order)!=8835:
        raise ValueError('Unexpected audio index')
    with path.open('w', encoding='utf-8', newline='') as fp:
        fp.write(pack('source')['start'])
        data=pack('vision')
        for title,key in [('pearlVision','vision'),('pearlEnglish','english')]:
            fp.write(f'<script type="application/octet-stream" id="{title}">'+data[key]+'</script>')
        fp.write('\n')
        del data
        tracks={}
        for group in dict.fromkeys(order.values()):
            tracks.update(pack(group))
        if len(tracks)!=len(order):
            raise ValueError('Incomplete audio')
        for uid in order:
            fp.write(f'<script type="application/octet-stream" id="audio-{uid}">'+tracks.pop(uid)+'</script>\n')
        fp.write('</body></html>')
    if digest(path)!=DESKTOP:
        raise ValueError('Original desktop document could not be matched')

def put(archive, name, data, executable=False):
    info=ZipInfo(name, (2026,12,24,12,0,0))
    info.external_attr=(0o100755 if executable else 0o100644) << 16
    info.create_system=3
    info.compress_type=ZIP_DEFLATED
    with archive.open(info,'w') as out:
        if isinstance(data,Path):
            with data.open('rb') as f: shutil.copyfileobj(f,out,length=1024*1024)
        else: out.write(data if isinstance(data,bytes) else data.encode('utf-8'))

def build(src, dest):
    dest.mkdir(exist_ok=True,parents=True)
    wrapper=HERE/'mac-wrapper.zip'
    if digest(wrapper)!=MAC:
        raise ValueError('Unexpected Mac wrapper')
    tips='\nOpen a class to hear the first word. Use the speaker to replay it.\nUse Export backup before moving devices or clearing browser data.\nRestore a backup in Preferences. Progress stays on this device.\nPublished exam papers may need a connection or a saved PDF.\n\nWeb edition and help\n'+SITE+'\n'+SITE+'downloads/\n'
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)/'mobile'
        unpack(src,folder)
        doc=Path(tmp)/'Pearl.html'
        desktop(folder,doc)
        print('Desktop HTML matches the original. Creating archives.',flush=True)
        with ZipFile(wrapper) as binary, ZipFile(dest/'Pearl-Mac.zip','w') as archive:
            for n in binary.namelist(): put(archive,n,binary.read(n),n.endswith('MacOS/Pearl'))
            put(archive,'Pearl.app/Contents/Resources/Pearl.html',doc)
            put(archive,'Read me.txt','Pearl for Mac  |  macOS 14 or later  |  Apple silicon and Intel\n\nOpen the ZIP, move Pearl.app to Applications and open it.\nThis build is locally signed and has not been notarized by Apple.\nIf macOS blocks the app, use the web edition below. You can also\nControl-click Pearl.app, choose Show Package Contents and open\nContents > Resources > Pearl.html in a desktop browser.\n'+tips)
        with ZipFile(dest/'Pearl-Windows.zip','w') as archive:
            put(archive,'Pearl.html',folder/'index.html')
            put(archive,'pearl.png',folder/'pearl.png')
            put(archive,'Read me.txt','Pearl for Windows  |  Offline browser edition\r\n\r\nRight-click the ZIP and choose Extract All. Open the extracted folder\r\nand double-click Pearl.html. Choose Microsoft Edge or Chrome if asked.\r\nKeep Pearl.html, pearl.png and the media folder together.\r\nNo installer is needed.\r\n'+tips.replace('\n','\r\n'))
            for f in sorted((folder/'media').glob('*.js')):
                put(archive,'media/'+f.name,f)
    for name in ('Pearl-Mac.zip','Pearl-Windows.zip'):
        path=dest/name
        with ZipFile(path) as zip_file:
            if zip_file.testzip() is not None: raise ValueError('Damaged file in '+name)
        print(digest(path),name,path.stat().st_size,flush=True)
if __name__=='__main__':
    build(Path(sys.argv[1]),Path(sys.argv[2]))
