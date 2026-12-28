"""Pixel-art de UTN FRC CODE, renderizado con medios bloques Unicode."""

from rich.style import Style
from rich.text import Text

ACCENT = "#43cdef"
SHADOW = "#3995ac"
WHITE = "#edf2f6"

FONT = {
    "U": ("1100011", "1100011", "1100011", "1100011", "1100011", "1100011", "1111111", "0111110"),
    "T": ("1111111", "1111111", "0011100", "0011100", "0011100", "0011100", "0011100", "0011100"),
    "N": ("1100011", "1110011", "1110011", "1101011", "1101011", "1100111", "1100111", "1100011"),
    "F": ("1111111", "1111111", "1100000", "1111110", "1111110", "1100000", "1100000", "1100000"),
    "R": ("1111110", "1111111", "1100011", "1111110", "1111000", "1101100", "1100110", "1100011"),
    "C": ("0111110", "1111111", "1100000", "1100000", "1100000", "1100000", "1111111", "0111110"),
    " ": ("000",) * 8,
}

CODE_FONT = {
    "C": ("0111111", "1111111", "1100000", "1100000", "1100000", "1100000", "1100000", "1111111", "0111111"),
    "O": ("0111110", "1111111", "1100011", "1100011", "1100011", "1100011", "1100011", "1111111", "0111110"),
    "D": ("1111100", "1111110", "1100011", "1100011", "1100011", "1100011", "1100011", "1111110", "1111100"),
    "E": ("1111111", "1111111", "1100000", "1111100", "1111100", "1100000", "1100000", "1111111", "1111111"),
}


def word_pixels(word, font, gap=1):
    return [list(map(int, ("0" * gap).join(font[letter][y] for letter in word)))
            for y in range(len(font[word[0]]))]


def resize(pixels, width, height):
    source_h, source_w = len(pixels), len(pixels[0])
    return [[pixels[min(y * source_h // height, source_h - 1)][min(x * source_w // width, source_w - 1)]
             for x in range(width)] for y in range(height)]


def logo_pixels():
    upper = []
    for y in range(13):
        if y < 5:
            left, right = 0, 3
        elif y < 7:
            left, right = 0, 4
        elif y < 9:
            left, right = 1, 5
        elif y < 10:
            left, right = 2, 7
        elif y < 11:
            left, right = 3, 9
        elif y < 12:
            left, right = 4, 9
        else:
            left, right = 5, 9
        upper.append([int(left <= x <= right or 8 <= x <= 11 or 19-right <= x <= 19-left)
                      for x in range(20)])
    return upper + [[1] * 20 for _ in range(4)] + upper[::-1]


def pixel_text(pixels, foreground, shadow=None):
    """Representa dos filas de píxeles por cada fila de terminal."""
    h, w = len(pixels), len(pixels[0])
    if shadow:
        canvas = [[None] * (w + 2) for _ in range(h + 2)]
        for y in range(h):
            for x in range(w):
                if pixels[y][x] and any(
                    not (0 <= y+dy < h and 0 <= x+dx < w) or not pixels[y+dy][x+dx]
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                ):
                    canvas[y+2][x+2] = shadow
        for y in range(h):
            for x in range(w):
                if pixels[y][x]:
                    canvas[y][x] = foreground
    else:
        canvas = [[foreground if value else None for value in row] for row in pixels]

    if len(canvas) % 2:
        canvas.append([None] * len(canvas[0]))
    result = Text(no_wrap=True, overflow="crop")
    for y in range(0, len(canvas), 2):
        if y:
            result.append("\n")
        for top, bottom in zip(canvas[y], canvas[y+1]):
            if top and bottom:
                result.append("█" if top == bottom else "▀", Style(color=top, bgcolor=None if top == bottom else bottom))
            elif top:
                result.append("▀", style=top)
            elif bottom:
                result.append("▄", style=bottom)
            else:
                result.append(" ")
    return result


def logo_art(width, height):
    return pixel_text(resize(logo_pixels(), width, height), ACCENT)


def title_art(width, compact=False):
    # The white wordmark and large cyan CODE have independent pixel sizes.
    header = resize(word_pixels("UTN FRC", FONT), min(width, 51), 8)
    code_width = min(width - 2, 55)
    code_height = max(9, round(code_width * (0.26 if compact else 0.32)))
    code = resize(word_pixels("CODE", CODE_FONT, gap=2), code_width, code_height)
    return pixel_text(header, WHITE), pixel_text(code, ACCENT, SHADOW)
