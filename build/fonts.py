#!/usr/bin/env python3
"""페이지에 쓰인 글자만 남긴 글꼴을 assets/fonts 에 만든다.
사용법: python3 build/fonts.py <Pretendard 폴더> <NotoSerifKR-Bold.otf> <IBM Plex Mono woff2>
글을 고쳐 새 글자가 나오면 다시 돌리세요. 없는 글자는 기기 글꼴로 보입니다."""
import glob, os, subprocess, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pre, serif, mono = sys.argv[1:4]
text = ''.join(open(f, encoding='utf-8').read() for f in glob.glob(root + '/*.html') + glob.glob(root + '/spot/*.html') + [root + '/script.js', root + '/assets/spots.js'])
chars = ''.join(sorted(set(text) | set(chr(c) for c in range(32, 127))))
os.makedirs(root + '/assets/fonts', exist_ok=True)
tmp = '/tmp/frame-chars.txt'
for src, out, t in ((pre + '/Pretendard-Regular.woff2', 'pretendard-400', chars), (pre + '/Pretendard-Bold.woff2', 'pretendard-700', chars), (serif, 'serif-700', chars), (mono, 'mono-500', ''.join(c for c in chars if ord(c) < 0x250))):
    open(tmp, 'w', encoding='utf-8').write(t)
    subprocess.run([sys.executable, '-m', 'fontTools.subset', src, '--text-file=' + tmp, '--flavor=woff2', '--layout-features=kern,liga,tnum', '--output-file=%s/assets/fonts/%s.woff2' % (root, out)], check=True)
    print(out, os.path.getsize('%s/assets/fonts/%s.woff2' % (root, out)) // 1024, 'KB')
