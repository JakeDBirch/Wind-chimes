#!/usr/bin/env python3
"""Draws the app icon: a wind chime seen from the side, as a silhouette.

A top plate, five tubes of uneven length on short cords, the striker
on the centre cord and the wind sail under it, hanging still. Drawn at four times the size and scaled down.

    python3 scripts/make_icon.py
"""
import os
from PIL import Image, ImageDraw

S = 4                       # supersampling
N = 1024 * S
OUT = os.path.join(os.path.dirname(__file__), '..', 'ios', 'App', 'App',
                   'Assets.xcassets', 'AppIcon.appiconset', 'AppIcon-512@2x.png')

INK = (20, 66, 46)          # the silhouette, the app's deep green
AMBER = (240, 176, 62)      # the striker, the colour of a struck chime on screen
SCALE = 1.2                 # how large the drawing sits in the square
GROUND = (216, 236, 225)   # one flat pale green


def s(v):
    return v * S


def background():
    return Image.new('RGB', (N, N), GROUND)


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
                            radius=s(16), fill=INK)
    return draw


def striker(d, x, y, length):
    d.line([(s(x), s(y)), (s(x), s(y + length))], fill=INK, width=s(7))
    r = 50
    cy = y + length * 0.52
    d.ellipse([s(x - r), s(cy - r), s(x + r), s(cy + r)], fill=AMBER, outline=INK, width=s(12))
    # the wind sail: a leaf on the end of the cord
    w, h = 54, 128
    ty = y + length
    d.polygon([(s(x), s(ty - 6)), (s(x + w), s(ty + h * 0.55)), (s(x), s(ty + h * 0.55)), (s(x - w), s(ty + h * 0.55))], fill=INK)
    d.ellipse([s(x - w), s(ty + h * 0.55 - w), s(x + w), s(ty + h * 0.55 + w)], fill=INK)


def main():
    img = background().convert('RGBA')
    layer = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # the plate, seen edge on
    plate_y = 238
    d.rounded_rectangle([s(248), s(plate_y - 24), s(776), s(plate_y + 24)], radius=s(12), fill=INK)

    # tubes: (x, length, swing in degrees)
    for x, length, angle in ((304, 480, 0), (408, 290, 0), (512, 190, 0), (616, 380, 0), (720, 550, 0)):
        hanging(layer, (x, plate_y + 10), length, angle, tube())
    hanging(layer, (512, plate_y + 240), 295, 0, striker)

    # crop to the drawing, enlarge it, and set it in the middle of the square
    art = layer.crop(layer.getbbox())
    art = art.resize((round(art.width * SCALE), round(art.height * SCALE)), Image.LANCZOS)
    img.alpha_composite(art, ((N - art.width) // 2, (N - art.height) // 2))
    img.convert('RGB').resize((1024, 1024), Image.LANCZOS).save(OUT)
    print('wrote', os.path.normpath(OUT))


if __name__ == '__main__':
    main()
