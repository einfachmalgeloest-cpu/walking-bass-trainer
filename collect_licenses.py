"""Copy upstream license notices and fetch official license texts for a build.
Only needed when preparing a distribution, not at application runtime.
"""
from pathlib import Path
from importlib import metadata
import shutil,sys,os,urllib.request,re
from html.parser import HTMLParser

ROOT=Path(__file__).resolve().parent
DEST=ROOT/'LICENSES';DEST.mkdir(exist_ok=True)

def collect_installed():
    names=['PySide6','PySide6_Essentials','PySide6_Addons','shiboken6','PyGuitarPro','attrs','numpy','PyInstaller']
    entries=[]
    for name in names:
        d=metadata.distribution(name);license=d.metadata.get('License-Expression') or d.metadata.get('License')
        entries.append(f'{name} {d.version}\nLicense: {license}\n')
        for f in d.files or []:
            if ('LICENSE' in str(f).upper() or 'COPYING' in str(f).upper()) and '.dist-info' in str(f):
                target=DEST/name/Path(str(f).split('.dist-info/',1)[-1]);target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(d.locate_file(f),target)
    python_license=Path(sys.base_prefix)/'LICENSE.txt'
    if python_license.exists():shutil.copyfile(python_license,DEST/'Python-LICENSE.txt')
    else:raise FileNotFoundError('Python LICENSE.txt missing')
    text='''THIRD-PARTY NOTICES — Walking Bass Trainer 1.0.0

Original application source is licensed under MIT; see LICENSE.txt.
Qt / PySide6 / Shiboken6 and PyGuitarPro are used under LGPL v3.
They are unmodified. Qt is dynamically linked. The portable distribution retains
separate replaceable DLLs and pyd files; the application source and rebuild script
are supplied. PyGuitarPro is collected as replaceable Python source files.
No commercial Qt license is required for this LGPL distribution.

Official corresponding sources / exact-version package sources:
Qt 6.12.0: https://download.qt.io/official_releases/qt/6.12/6.12.0/submodules/
Qt for Python / Shiboken 6.12.0:
https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.12.0-src/
PyGuitarPro 0.11: https://pypi.org/project/PyGuitarPro/0.11/#files
NumPy 2.5.5: https://pypi.org/project/numpy/2.5.5/#files
attrs 26.1.0: https://pypi.org/project/attrs/26.1.0/#files
CPython 3.13.17: https://www.python.org/downloads/source/
PyInstaller 6.22.3: https://pypi.org/project/pyinstaller/6.22.3/#files

License texts copied from installed packages are in LICENSES/.
Qt upstream third-party attribution texts are in LICENSES/Qt-attributions/.
Primary licensing documentation: https://doc.qt.io/qtforpython-6/licenses.html
and https://doc.qt.io/qt-6/licensing.html

The Core, Gui, Widgets, Network and Multimedia Qt runtime dependencies and their
required Windows plugins are used. Qt PDF, Qt Virtual Keyboard and QML/Quick
plugins are excluded. The audio device implementation is built into
Qt Multimedia; FFmpeg media plugins and FFmpeg DLLs are excluded from this build.
There are no voice recordings, soundfonts, sampled instruments, stock images or
redistributed Windows fonts. The instrument waveforms and app icon are original
programmatic assets. Fonts are provided by the user's operating system.

Microsoft Visual C++ runtime files, where collected by PyInstaller, are the
redistributable runtime components required by the official Python/Qt wheels.
https://learn.microsoft.com/cpp/windows/redistributing-visual-cpp-files

Build and test tools (PyInstaller, pytest) are not application runtime services.
PyInstaller's GPL license has a bootloader distribution exception; its full notice
is included. No reverse-engineering restriction is imposed by this application.

INSTALLED VERSIONS AND LICENSE IDENTIFIERS

'''+ '\n'.join(entries)
    (ROOT/'THIRD_PARTY_NOTICES.txt').write_text(text,encoding='utf-8')


class Plain(HTMLParser):
    def __init__(self):super().__init__();self.parts=[];self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style'):self.skip+=1
        if tag in ('p','br','pre','h1','h2','h3','li','tr'):self.parts.append('\n')
    def handle_endtag(self,tag):
        if tag in ('script','style'):self.skip=max(0,self.skip-1)
        if tag in ('p','pre','li','h1','h2','h3'):self.parts.append('\n')
    def handle_data(self,data):
        if not self.skip:self.parts.append(data)


def fetch_texts():
    # Do not write an inherited TLS debugging key log outside the project.
    os.environ.pop('SSLKEYLOGFILE',None)
    def get(url):
        request=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(request,timeout=25) as response:return response.read()
    for name,url in [('GPL-3.0.txt','https://raw.githubusercontent.com/spdx/license-list-data/main/text/GPL-3.0-only.txt'),('LGPL-3.0.txt','https://raw.githubusercontent.com/spdx/license-list-data/main/text/LGPL-3.0-only.txt'),('GFDL-1.3.txt','https://raw.githubusercontent.com/spdx/license-list-data/main/text/GFDL-1.3-only.txt')]:
        path=DEST/name
        if not path.exists():path.write_bytes(get(url))
    target=DEST/'Qt-attributions';target.mkdir(exist_ok=True)
    urls=set()
    for module in ['qtcore','qtgui','qtwidgets','qtnetwork','qtmultimedia']:
        page=get(f'https://doc.qt.io/qt-6/{module}-index.html').decode('utf-8')
        for link in re.findall(r'href="([^"]+)"',page):
            if 'attribution-' in link and link.endswith('.html'):urls.add('https://doc.qt.io/qt-6/'+link)
    for url in sorted(urls):
        path=target/(url.rsplit('/',1)[-1].replace('.html','.txt'))
        if path.exists():continue
        page=get(url).decode('utf-8')
        # Preserve the complete upstream attribution section including copyright
        # and license text. Qt documentation itself is covered by GFDL 1.3.
        match=re.search(r'<div class="descr"[^>]*>(.*?)<!-- @@@',page,re.S)
        body=match.group(1) if match else page[page.find('<h1'):page.find('<footer') if '<footer' in page else len(page)]
        parser=Plain();parser.feed(body)
        path.write_text('Upstream notice: '+url+'\n\n'+''.join(parser.parts).strip()+'\n',encoding='utf-8')
        print('notice '+path.name,flush=True)
    print(f'{len(urls)} Qt attribution pages collected',flush=True)

if __name__=='__main__':
    collect_installed()
    if '--offline' not in sys.argv:fetch_texts()
