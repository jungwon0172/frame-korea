#!/usr/bin/env python3
"""photos.txt의 사진을 내려받아 화면용(1280)과 카드용(480)으로 줄여 assets/photos 에 둔다."""
import io, os, sys, time, urllib.error, urllib.parse, urllib.request
from PIL import Image, ImageCms, ImageOps
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(os.path.dirname(here), 'assets/photos'); os.makedirs(out, exist_ok=True)
Image.MAX_IMAGE_PIXELS = 60_000_000
for l in open(here + '/content/photos.txt', encoding='utf-8'):
    p = l.rstrip('\n').split('|'); f = '%s/%s.jpg' % (out, p[0])
    if len(p) < 4 or (os.path.exists(f) and '--force' not in sys.argv): continue
    name = urllib.parse.quote(p[1].replace(' ', '_'))
    for w in ('?width=1280', ''):
        try:
            b = urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/wiki/Special:FilePath/' + name + w, headers={'User-Agent': 'PhotoFetch/1.0 (generic client)'}), timeout=60).read(); break
        except urllib.error.HTTPError as x:
            print(p[0], x.code, w); b = None; time.sleep(20)
    if not b: continue
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(b)))
    if im.info.get('icc_profile'):
        try: im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(im.info['icc_profile'])), ImageCms.createProfile('sRGB'), outputMode='RGB')
        except Exception: pass
    im = im.convert('RGB'); im.info.pop('icc_profile', None)
    big = im.copy(); big.thumbnail((1280, 1280), Image.LANCZOS); big.save(f, quality=78, progressive=True, optimize=True)
    ImageOps.fit(im, (480, 320), Image.LANCZOS, centering=(.5, .5)).save(f[:-4] + '-s.jpg', quality=74, progressive=True, optimize=True)
    print(p[0], big.size, os.path.getsize(f) // 1024); time.sleep(6)
