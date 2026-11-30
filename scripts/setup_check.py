# -*- coding: utf-8 -*-
"""فحص الجهاز: يتأكد إن أدوات الفيديو كلها موجودة، ويعطيك أمر تثبيت اللي ناقص.

  python setup_check.py          فحص بس
  python setup_check.py --fix    يثبّت مكتبات بايثون الناقصة بنفسه (numpy, scipy)
"""
import os, platform, shutil, subprocess, sys

try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass

OS = platform.system()          # Windows / Darwin / Linux
WIN, MAC = OS == 'Windows', OS == 'Darwin'
HF_VER = 'hyperframes@0.9.23'
missing = []


def ver(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=120)
        return (r.stdout or r.stderr).strip().splitlines()[0] if r.returncode == 0 else None
    except Exception:
        return None


def how(tool):
    if WIN:
        return {'node': 'winget install OpenJS.NodeJS.LTS',
                'ffmpeg': 'winget install Gyan.FFmpeg',
                'python': 'winget install Python.Python.3.13'}[tool]
    if MAC:
        return {'node': 'brew install node', 'ffmpeg': 'brew install ffmpeg', 'python': 'brew install python'}[tool]
    return {'node': 'sudo apt install nodejs npm', 'ffmpeg': 'sudo apt install ffmpeg', 'python': 'sudo apt install python3 python3-pip'}[tool]


def row(ok, name, detail):
    print(('✅ ' if ok else '❌ ') + name + (' — ' + detail if detail else ''))


# 1) Python
pv = sys.version_info
ok = pv >= (3, 9)
row(ok, 'Python', f'{pv.major}.{pv.minor}' + ('' if ok else ' (لازم 3.9 أو أحدث) ← ' + how('python')))
if not ok: missing.append('python')

# 2) Python libraries
libs = []
for m in ('numpy', 'scipy'):
    try: __import__(m)
    except ImportError: libs.append(m)
if libs and '--fix' in sys.argv:
    print('… أثبّت مكتبات بايثون:', ' '.join(libs))
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--user', *libs])
    still = []
    for m in libs:
        try: __import__(m)
        except ImportError: still.append(m)
    libs = still
row(not libs, 'مكتبات بايثون (numpy, scipy)', ('ناقص: ' + ' '.join(libs) + f' ← {os.path.basename(sys.executable)} -m pip install ' + ' '.join(libs)) if libs else '')
if libs: missing.append('pylibs')

# 3) Node + npx (HyperFrames runs through npx)
nv = ver(['node', '--version'])
ok = bool(nv) and int(nv.lstrip('v').split('.')[0]) >= 18
row(ok, 'Node.js', (nv or 'مو موجود') + ('' if ok else ' (لازم 18 أو أحدث) ← ' + how('node')))
if not ok: missing.append('node')
npx = shutil.which('npx.cmd' if WIN else 'npx') or shutil.which('npx')
row(bool(npx), 'npx', '' if npx else 'يجي مع Node.js ← ' + how('node'))

# 4) FFmpeg + ffprobe
fv = ver(['ffmpeg', '-version']); pv2 = ver(['ffprobe', '-version'])
ok = bool(fv and pv2)
row(ok, 'FFmpeg', (fv.split(' Copyright')[0] if fv else 'مو موجود') + ('' if ok else ' ← ' + how('ffmpeg')))
if not ok: missing.append('ffmpeg')

# 5) HyperFrames CLI (downloads on first use)
if npx and 'node' not in missing:
    hv = ver([npx, '--yes', HF_VER, '--version'])
    row(bool(hv), 'HyperFrames', hv or f'ما اشتغل — جرّب: npx --yes {HF_VER} --version')
    if not hv: missing.append('hyperframes')
else:
    row(False, 'HyperFrames', 'ثبّت Node.js أول، وبعدها أعد الفحص')

print()
if missing:
    print('❌ فيه أدوات ناقصة. ثبّتها بالأوامر اللي فوق، سكّر الترمنال وافتحه من جديد، وأعد الفحص.')
    if WIN: print('   (بعد winget لازم تفتح نافذة جديدة عشان الأداة تنعرف)')
    sys.exit(1)
print('✅ كل شي جاهز. أول رندر ينزّل متصفح للتصوير، فبياخذ وقت أطول شوي.')
