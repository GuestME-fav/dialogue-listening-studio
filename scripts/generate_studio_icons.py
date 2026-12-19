"""Regenerate the Dialogue Listening Studio icons using Pillow."""

from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

SCALE = 4
INK = '#0b1b37'
WHITE = '#ffffff'
MINT = '#43eed1'


def points(coordinates):
    return [(round(x * SCALE), round(y * SCALE)) for x, y in coordinates]


def right_half_ellipse(center, radii):
    x, y = center
    width, height = radii
    return [
        (x + width * cos(angle), y + height * sin(angle))
        for angle in (pi * (index / 48 - 0.5) for index in range(49))
    ]


def cubic(start, control1, control2, end):
    coordinates = zip(start, control1, control2, end, strict=True)
    x, y = tuple(coordinates)
    for index in range(25):
        t = index / 24
        s = 1 - t
        weights = (s**3, 3 * s**2 * t, 3 * s * t**2, t**3)
        yield (
            sum(a * b for a, b in zip(x, weights)),
            sum(a * b for a, b in zip(y, weights)),
        )


def render_icons() -> None:
    canvas = Image.new('RGBA', (256 * SCALE, 256 * SCALE))
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(points([(12, 12), (244, 244)]), radius=46 * SCALE, fill=INK)

    draw.polygon(
        points([(34, 78), *right_half_ellipse((62, 128), (37, 50)), (34, 178)]),
        fill=WHITE,
    )
    draw.polygon(
        points([(51, 95), *right_half_ellipse((62, 128), (20, 33)), (51, 161)]),
        fill=INK,
    )
    draw.polygon(
        points([(110, 78), (127, 78), (127, 161), (158, 161), (158, 178), (110, 178)]),
        fill=WHITE,
    )

    start, middle, end = (218, 94), (193, 127), (171, 163)
    upper = list(cubic(start, (182, 66), (150, 112), middle))
    lower = list(cubic(middle, (241, 144), (210, 192), end))
    draw.line(points(upper + lower), fill=MINT, width=17 * SCALE, joint='curve')
    for x, y in (start, end):
        draw.ellipse(points([(x - 8.5, y - 8.5), (x + 8.5, y + 8.5)]), fill=MINT)

    assets = Path(__file__).resolve().parents[1] / 'src/kokoro_studio/assets'
    assets.mkdir(exist_ok=True)
    canvas.resize((192, 192), Image.Resampling.LANCZOS).save(
        assets / 'studio.png', optimize=True
    )
    canvas.save(
        assets / 'studio.ico',
        sizes=[(size, size) for size in (16, 24, 32, 48, 64, 128, 256)],
    )
    canvas.resize((512, 512), Image.Resampling.LANCZOS).save(assets / 'studio.icns')


if __name__ == '__main__':
    render_icons()
