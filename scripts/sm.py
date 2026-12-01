# -*- coding: utf-8 -*-
"""shatwi-motion — أمر واحد للمشروع كامل.

  python sm.py new <folder> [--example]   مشروع جديد من القالب (--example = مع مثال جاهز)
  python sm.py build <folder>             spec.json → index.html (سريع، بدون رندر)
  python sm.py check <folder>             build + فحص HyperFrames + لقطات للمراجعة
  python sm.py render <folder>            build + check + render + موسيقى + ميكس + دمج + فحص جودة
  python sm.py remix <folder>             يعيد الصوت والموسيقى والدمج بس (بدون رندر الصورة)
  python sm.py fonts <folder>             لقطة لنفس المشهد بالخطين عشان تختار

المخرجات: <folder>/out/<اسم>.mp4 + <اسم>-cover.jpg
"""
import json, os, shutil, subprocess, sys
from pathlib import Path

try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / 'template'
HF_VER = 'hyperframes@0.9.23'
PY = sys.executable
NPX = 'npx.cmd' if os.name == 'nt' else 'npx'


def die(msg):
    print('❌ ' + msg); sys.exit(1)


def run(cmd, cwd=None, quiet=False):
    r = subprocess.run(cmd, cwd=cwd, capture_output=quiet, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        if quiet: print(r.stdout[-3000:], r.stderr[-3000:])
        die('فشل الأمر: ' + ' '.join(map(str, cmd)))
    return r


def proj(p):
    p = Path(p).resolve()
    if not (p / 'hf' / 'spec.json').exists(): die(f'ما لقيت {p}/hf/spec.json — سو مشروع بـ: python sm.py new <اسم>')
    return p


def cmd_new(name, example=False):
    p = Path(name).resolve()
    if p.exists() and any(p.iterdir()): die(f'المجلد {p} موجود وفيه ملفات. اختر اسم ثاني.')
    (p / 'out').mkdir(parents=True, exist_ok=True); (p / 'work').mkdir(exist_ok=True)
    shutil.copytree(TEMPLATE, p / 'hf', ignore=shutil.ignore_patterns('spec.json'))
    src = ROOT / 'examples' / ('install.json' if example else 'blank.json')
    shutil.copy(src, p / 'hf' / 'spec.json')
    print(f'✅ المشروع جاهز: {p}\n   اكتب المشاهد في: {p / "hf" / "spec.json"}')


def cmd_build(p):
    run([PY, 'build.py'], cwd=p / 'hf')


def cmd_check(p):
    cmd_build(p)
    run([NPX, '--yes', HF_VER, 'check'], cwd=p / 'hf')
    print('✅ الفحص تمام. للقطات: npx --yes ' + HF_VER + ' snapshot (داخل hf/)')


def cmd_render(p, remix=False):
    cmd_build(p)
    spec = json.load(open(p / 'hf' / 'spec.json', encoding='utf8'))
    name = spec.get('name') or p.name
    work, out = p / 'work', p / 'out'
    work.mkdir(exist_ok=True); out.mkdir(exist_ok=True)
    silent = work / 'video.mp4'
    if remix and not silent.exists(): die('ما فيه رندر سابق. شغّل render أول.')
    if not remix:
        print('… الرندر (أول مرة ياخذ وقت لأنه ينزّل كروم)')
        run([NPX, '--yes', HF_VER, 'render', '-o', str(silent), '--quality', 'delivery', '--quiet'], cwd=p / 'hf')
    dur = json.load(open(p / 'hf' / 'sfx.json', encoding='utf8'))['dur']
    if spec.get('music', True):
        run([PY, str(ROOT / 'scripts' / 'music.py'), str(dur), str(work / 'music.wav'), str(spec.get('music_seed', 7))], quiet=True)
    elif (work / 'music.wav').exists():
        (work / 'music.wav').unlink()
    run([PY, str(ROOT / 'scripts' / 'mix.py'), str(p)])
    final = out / f'{name}.mp4'
    run(['ffmpeg', '-y', '-v', 'error', '-i', str(silent), '-i', str(work / 'mix.wav'), '-map', '0:v', '-map', '1:a',
         '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-map_metadata', '-1', '-movflags', '+faststart', str(final)])
    run(['ffmpeg', '-y', '-v', 'error', '-i', str(final), '-frames:v', '1', '-q:v', '2', str(out / f'{name}-cover.jpg')])
    print(f'✅ الفيديو: {final}')
    r = subprocess.run([PY, str(ROOT / 'scripts' / 'qa.py'), str(final)])
    sys.exit(r.returncode)


def cmd_fonts(p):
    spec_path = p / 'hf' / 'spec.json'
    orig = spec_path.read_text(encoding='utf8')
    spec = json.loads(orig)
    try:
        for f in ('Alexandria', 'Cairo'):
            spec['font'] = f
            spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding='utf8')
            cmd_build(p)
            o = p / 'work' / f'font-{f}.png'
            run([NPX, '--yes', HF_VER, 'render', '-o', str(p / 'work' / f'_f-{f}.mp4'), '--quality', 'draft', '--end', '0.5', '--quiet'], cwd=p / 'hf')
            run(['ffmpeg', '-y', '-v', 'error', '-ss', '0', '-i', str(p / 'work' / f'_f-{f}.mp4'), '-frames:v', '1', str(o)])
            print('🖼 ', o)
    finally:
        spec_path.write_text(orig, encoding='utf8')


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 2: print(__doc__); sys.exit(0)
    c, target = a[0], a[1]
    if c == 'new': cmd_new(target, '--example' in a)
    elif c == 'build': cmd_build(proj(target)); print('✅ build')
    elif c == 'check': cmd_check(proj(target))
    elif c == 'render': cmd_render(proj(target))
    elif c == 'remix': cmd_render(proj(target), remix=True)
    elif c == 'fonts': cmd_fonts(proj(target))
    else: print(__doc__)
