#!/usr/bin/env python3
"""Draws the app icon: a wind chime seen from the side, as a silhouette.

A hook, a top plate, five tubes of uneven length on short cords, the striker
on the centre cord and the wind sail under it, leaning a little as if a breeze
had just caught them. Drawn at four times the size and scaled down.

    python3 scripts/make_icon.py
"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter

S = 4                       # supersampling
N = 1024 * S
OUT = os.path.join(os.path.dirname(__file__), '..', 'ios', 'App', 'App',
                   'Assets.xcassets', 'AppIcon.appiconset', 'AppIcon-512@2x.png')

INK = (38, 92, 66)          # the silhouette, the app's deep green
AMBER = (240, 176, 62)      # the striker, the colour of a struck chime on screen
TOP, BOTTOM = (214, 234, 222), (150, 196, 172)


def s(v):
    return v * S


def background():
    img = Image.new('RGB', (N, N))
    px = ImageDraw.Draw(img)
    for y in range(N):
        t = y / (N - 1)
        px.line([(0, y), (N, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(TOP, BOTTOM)))
    # a soft light behind the chimes
    glow = Image.new('L', (N, N), 0)
    ImageDraw.Draw(glow).ellipse([s(160), s(180), s(864), s(884)], fill=90)
    glow = glow.filter(ImageFilter.GaussianBlur(s(110)))
    return Image.composite(Image.new('RGB', (N, N), (236, 246, 240)), img, glow)


def hanging(layer, top_xy, length, angle, draw_fn):
    """Draws something hanging from top_xy, swung by `angle` degrees about that point."""
    part = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(part), top_xy[0], top_xy[1], length)
    part = part.rotate(angle, resample=Image.BICUBIC, center=(s(top_xy[0]), s(top_xy[1])))
    layer.alpha_composite(part)


def tube(width=64, cord=46):
    def draw(d, x, y, length):
        d.line([(s(x), s(y)), (s(x), s(y + cord))], fill=INK, width=s(7))
        d.rounded_rectangle([s(x - width / 2), s(y + cord), s(x + width / 2), s(y + cord + length)],
                            radius=s(width / 2), fill=INK)
    return draw


def striker(d, x, y, length):
    d.line([(s(x), s(y)), (s(x), s(y + length))], fill=INK, width=s(7))
    r = 50
    cy = y + length * 0.52
    d.ellipse([s(x - r), s(cy - r), s(x + r), s(cy + r)], fill=AMBER, outline=INK, width=s(12))
    # the wind sail: a leaf on the end of the cord
    w, h = 54, 128
    ty = y + length
    d.polygon([(s(x), s(ty - 6)), (s(x + w), s(ty + h * 0.55)), (s(x), s(ty + h)), (s(x - w), s(ty + h * 0.55))], fill=INK)
    d.ellipse([s(x - w), s(ty + h * 0.55 - w), s(x + w), s(ty + h * 0.55 + w)], fill=INK)


def main():
    img = background().convert('RGBA')
    layer = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # hook and the cords down to the plate
    d.ellipse([s(482), s(62), s(542), s(122)], outline=INK, width=s(13))
    for x in (318, 706):
        d.line([(s(512), s(120)), (s(x), s(220))], fill=INK, width=s(9))
    # the plate, seen edge on
    plate_y = 238
    d.rounded_rectangle([s(248), s(plate_y - 24), s(776), s(plate_y + 24)], radius=s(24), fill=INK)

    # tubes: (x, length, swing in degrees)
    for x, length, angle in ((304, 440, 3.0), (408, 350, 1.5), (512, 220, 0.5), (616, 390, 2.5), (720, 490, 4.0)):
        hanging(layer, (x, plate_y + 10), length, angle, tube())
    hanging(layer, (512, plate_y + 270), 265, 5.0, striker)

    # a faint shadow under the silhouette for depth
    shadow = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    shadow.paste((20, 60, 44, 70), mask=layer.split()[3])
    shadow = shadow.filter(ImageFilter.GaussianBlur(s(10)))
    off = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    drop = s(34)             # the drawing sits a little low of centre, so the hook has air above it
    off.alpha_composite(shadow, (s(6), s(12) + drop))
    img.alpha_composite(off)
    img.alpha_composite(layer, (0, drop))
    img.convert('RGB').resize((1024, 1024), Image.LANCZOS).save(OUT)
    print('wrote', os.path.normpath(OUT))


if __name__ == '__main__':
    main()
