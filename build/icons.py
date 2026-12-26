"""사이트 아이콘을 만든다. 사용법: python3 build/icons.py"""
import os
from PIL import Image, ImageDraw
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def icon(n, pad=0.0):
    k = 1024; im = Image.new('RGB', (k, k), '#1B2A3D'); d = ImageDraw.Draw(im); s = lambda v: k / 2 + (v - 32) * k / 64 * (1 - pad)
    d.rectangle([s(12), s(16), s(52), s(48)], fill='#F6F3EC'); d.ellipse([s(35), s(21), s(45), s(31)], fill='#E8A93B')
    d.polygon([(s(12), s(48)), (s(25), s(28)), (s(34), s(41)), (s(40), s(34)), (s(52), s(48))], fill='#3F6C4F')
    return im.resize((n, n), Image.LANCZOS)
a = root + '/assets/'; os.makedirs(a, exist_ok=True)
for n in (180, 192, 512): icon(n).save(a + 'icon-%d.png' % n)
icon(512, .18).save(a + 'icon-mask.png'); icon(256).save(root + '/favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)])
open(a + 'icon.svg', 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><path fill="#1B2A3D" d="M0 0h64v64H0z"/><path fill="#F6F3EC" d="M12 16h40v32H12z"/><circle cx="40" cy="26" r="5" fill="#E8A93B"/><path fill="#3F6C4F" d="M12 48l13-20 9 13 6-7 12 14z"/></svg>')
