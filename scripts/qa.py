# -*- coding: utf-8 -*-
"""فحص الجودة قبل ما تنشر.

  python qa.py <video.mp4> [--max 150]

يفحص: المقاس 1080×1920 · الترميز · المدة ≤ 2:30 · العلو ‎-14 LUFS · الذروة · أول فريم مو أسود
· ما فيه شاشة سودا طويلة. ويطلع ورقة لقطات <اسم>-sheet.jpg فيها مناطق أزرار تيك توك وإنستقرام بالأحمر.
كود الخروج 1 = فيه شي لازم ينصلح.
"""
import json, re, subprocess, sys
from pathlib import Path

try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass

MAX_DUR, TARGET, TOL, TP_MAX = 150.0, -14.0, 1.5, -1.0
fails, warns, oks = [], [], []


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return p.stdout + p.stderr


def main(f, max_dur):
    f = Path(f)
    if not f.exists(): print('❌ الملف مو موجود:', f); sys.exit(1)
    info = json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(f)]))
    v = next((s for s in info['streams'] if s['codec_type'] == 'video'), None)
    a = next((s for s in info['streams'] if s['codec_type'] == 'audio'), None)
    dur = float(info['format']['duration'])
    if not v: fails.append('ما فيه فيديو')
    else:
        (oks if (v['width'], v['height']) == (1080, 1920) else fails).append(f"المقاس {v['width']}×{v['height']}")
        (oks if v['codec_name'] == 'h264' else warns).append(f"الترميز {v['codec_name']}")
    (oks if dur <= max_dur else fails).append(f'المدة {dur:.1f} ث' + ('' if dur <= max_dur else f' (أطول من {max_dur:.0f})'))
    if not a: warns.append('ما فيه صوت')
    else:
        s = run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(f), '-af', 'ebur128=peak=true', '-f', 'null', '-'])
        I = re.findall(r'I:\s*(-?[\d.]+)\s*LUFS', s); P = re.findall(r'Peak:\s*(-?[\d.]+)\s*dBFS', s)
        if I:
            i = float(I[-1]); (oks if abs(i - TARGET) <= TOL else fails).append(f'العلو {i:.1f} LUFS')
        if P:
            pk = float(P[-1]); (oks if pk <= TP_MAX + .5 else warns).append(f'الذروة {pk:.1f} dBFS')
    bd = run(['ffmpeg', '-hide_banner', '-i', str(f), '-vf', 'blackdetect=d=0.5:pix_th=0.08', '-an', '-f', 'null', '-'])
    blacks = re.findall(r'black_start:([\d.]+)', bd)
    (fails if blacks else oks).append('شاشة سودا عند ' + ', '.join(blacks) + ' ث' if blacks else 'ما فيه شاشة سودا')
    # contact sheet with the app-UI danger zones
    sheet = f.with_name(f.stem + '-sheet.jpg')
    n = 8; step = max(dur / n, .1)
    vf = (f"fps=1/{step:.3f},scale=270:480,"
          "drawbox=x=0:y=0:w=270:h=45:color=red@0.35:t=fill,"
          "drawbox=x=0:y=375:w=270:h=105:color=red@0.35:t=fill,"
          "drawbox=x=232:y=205:w=38:h=225:color=red@0.35:t=fill,"
          f"tile={n}x1")
    run(['ffmpeg', '-y', '-v', 'error', '-i', str(f), '-vf', vf, '-frames:v', '1', str(sheet)])
    for x in oks: print('✅', x)
    for x in warns: print('⚠️', x)
    for x in fails: print('❌', x)
    print('🖼  افتح الورقة وشيّك إن ما فيه نص تحت الأحمر وإن الحروف العربية متصلة:', sheet)
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    args = sys.argv[1:]
    if not args: print(__doc__); sys.exit(0)
    mx = float(args[args.index('--max') + 1]) if '--max' in args else MAX_DUR
    main(args[0], mx)
