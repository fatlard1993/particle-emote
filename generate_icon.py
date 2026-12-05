#!/usr/bin/env python3
"""Generate Particle Emote's mod menu icon: the menu, and the burst it throws.

Across the top, buttons from the emote grid as Pandorical draws them (vanilla's button face,
each wearing the particle sprite this mod ships for it), Love hovered. Below, Steve standing facing you on the grass, throwing off what Love throws: the game's own
heart particle, a burst of them round his shoulders and head, where Bursts sends them (chest
height, a little to each side, climbing on their own).

Three buttons rather than the grid's four across, so the row fits 128 pixels at x2. Steve, the
hearts and the buttons are all at x2, each with a one pixel dark rim so they hold against the
sky at 32px.

Pure stdlib PNG reader and writer (zlib + struct) so it runs without Pillow, the same script
generated art approach as the rest of the suite. Deterministic: re-running produces identical
bytes. Source pixels are read out of the vanilla Minecraft jar and this mod's emote sprites
and scaled nearest neighbour, never smoothed.

Usage: python3 generate_icon.py [path/to/minecraft.jar]
"""


import glob
import os
import struct
import sys
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))

CLEAR = (0, 0, 0, 0)
_JAR = None


def minecraft_version():
    """The version this mod targets, so the icon is cut from the same jar the
    mod is built against rather than whatever happens to be cached."""
    path = os.path.join(HERE, "gradle.properties")
    if not os.path.exists(path):
        return None
    for line in open(path):
        key, sep, value = line.partition("=")
        if sep and key.strip() == "minecraft_version":
            return value.strip()
    return None


def find_jar():
    """Loom caches the remapped Minecraft jars after a build; that is where the
    vanilla art comes from. Override with an argument or $MINECRAFT_JAR."""
    global _JAR
    if _JAR:
        return _JAR
    if len(sys.argv) > 1:
        _JAR = sys.argv[1]
        return _JAR
    if os.environ.get("MINECRAFT_JAR"):
        _JAR = os.environ["MINECRAFT_JAR"]
        return _JAR
    cache = os.path.expanduser("~/.gradle/caches/fabric-loom")
    names = ("minecraft-merged.jar", "minecraft-client.jar")
    found = []
    version = minecraft_version()
    if version:
        for name in names:
            found += glob.glob(os.path.join(cache, version, name))
    if not found:
        for name in names:
            found += glob.glob(os.path.join(cache, "*", name))
    if not found:
        sys.exit("no cached Minecraft jar found: build the mod once, "
                 "or pass a jar path as the first argument")
    _JAR = max(found, key=os.path.getmtime)
    return _JAR


def vanilla(name):
    """Read assets/minecraft/textures/<name> out of the vanilla jar."""
    with zipfile.ZipFile(find_jar()) as jar:
        return decode_png(jar.read("assets/minecraft/textures/" + name))


def decode_png(data):
    """Minimal PNG reader: no interlacing, every colour type and bit depth
    vanilla actually ships. Returns rows of RGBA tuples."""
    pos = 8
    idat = b""
    width = height = depth = ctype = None
    palette = trns = None
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if tag == b"IHDR":
            width, height, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
            assert interlace == 0, "interlaced PNG not supported"
        elif tag == b"PLTE":
            palette = body
        elif tag == b"tRNS":
            trns = body
        elif tag == b"IDAT":
            idat += body
        elif tag == b"IEND":
            break

    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    stride = (width * channels * depth + 7) // 8
    step = max(1, (channels * depth) // 8)
    raw = zlib.decompress(idat)
    out = bytearray(stride * height)
    prev = bytearray(stride)
    p = 0
    for y in range(height):
        filt = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if filt == 1:
            for i in range(step, stride):
                line[i] = (line[i] + line[i - step]) & 0xFF
        elif filt == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif filt == 3:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif filt == 4:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                b = prev[i]
                c = prev[i - step] if i >= step else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        out[y * stride:(y + 1) * stride] = line
        prev = line

    pixels = []
    if depth < 8:
        per = 8 // depth
        mask = (1 << depth) - 1
        for y in range(height):
            base = y * stride
            row = []
            for x in range(width):
                i = x * channels
                value = (out[base + i // per] >> (8 - depth * (i % per + 1))) & mask
                if ctype == 3:
                    r, g, b = palette[value * 3:value * 3 + 3]
                    a = trns[value] if trns and value < len(trns) else 255
                    row.append((r, g, b, a))
                else:
                    v = value * 255 // mask
                    key = trns and (trns[0] << 8 | trns[1]) == value
                    row.append((v, v, v, 0 if key else 255))
            pixels.append(row)
        return pixels

    for y in range(height):
        base = y * stride
        row = []
        for x in range(width):
            i = base + x * channels
            if ctype == 6:
                row.append(tuple(out[i:i + 4]))
            elif ctype == 2:
                rgb = bytes(out[i:i + 3])
                key = trns and bytes(trns[1::2]) == rgb
                row.append((out[i], out[i + 1], out[i + 2], 0 if key else 255))
            elif ctype == 4:
                row.append((out[i], out[i], out[i], out[i + 1]))
            elif ctype == 0:
                # A grey image's tRNS names one grey level that is clear: iron_ingot.png uses it.
                key = trns and trns[1] == out[i]
                row.append((out[i], out[i], out[i], 0 if key else 255))
            else:
                r, g, b = palette[out[i] * 3:out[i] * 3 + 3]
                a = trns[out[i]] if trns and out[i] < len(trns) else 255
                row.append((r, g, b, a))
        pixels.append(row)
    return pixels


def write_png(path, pixels):
    """pixels: rows of RGBA tuples."""
    height = len(pixels)
    width = len(pixels[0])
    raw = b"".join(b"\x00" + b"".join(bytes(px) for px in row) for row in pixels)

    def chunk(tag, body):
        c = tag + body
        return struct.pack(">I", len(body)) + c + struct.pack(">I", zlib.crc32(c))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%dx%d)" % (path, width, height))


def scale(pixels, n):
    """Nearest neighbour only: these are pixel textures, never smooth them."""
    return [[px for px in row for _ in range(n)] for row in pixels for _ in range(n)]

def here(path):
    """A texture this mod ships, read from the repo rather than the jar."""
    with open(os.path.join(HERE, path), "rb") as f:
        return decode_png(f.read())



def blend(dst, src):
    """src over dst, the way the GUI composites a translucent sprite."""
    a = src[3]
    if a == 255:
        return src
    if a == 0:
        return dst
    return tuple((src[i] * a + dst[i] * (255 - a)) // 255 for i in range(3)) + (255,)


def paste(canvas, sprite, left, top, colour=None):
    """Lay sprite over canvas with its alpha, optionally multiplied by an ARGB tint the way
    blitSprite tints, skipping anything off the edge."""
    for y, row in enumerate(sprite):
        for x, px in enumerate(row):
            if px[3] == 0 or not (0 <= top + y < len(canvas) and 0 <= left + x < len(canvas[0])):
                continue
            if colour:
                px = (px[0] * colour[0] // 255, px[1] * colour[1] // 255, px[2] * colour[2] // 255,
                      px[3] * colour[3] // 255)
            canvas[top + y][left + x] = blend(canvas[top + y][left + x], px)


def rect(canvas, left, top, width, height, colour):
    for y in range(top, top + height):
        for x in range(left, left + width):
            if 0 <= y < len(canvas) and 0 <= x < len(canvas[0]):
                canvas[y][x] = blend(canvas[y][x], colour)


def fill(colour, width, height):
    return [[colour] * width for _ in range(height)]


def crop(pixels, left, top, width, height):
    return [row[left:left + width] for row in pixels[top:top + height]]


def tint(pixels, colour):
    return [[(px[0] * colour[0] // 255, px[1] * colour[1] // 255, px[2] * colour[2] // 255, px[3])
             for px in row] for row in pixels]




OUT = os.path.join(HERE, "src/main/resources/assets/particle-emote/icon.png")
EMOTE = "src/main/resources/assets/particle-emote/textures/gui/sprites/emote/%s.png"

SKY = (0x78, 0xA7, 0xFF, 255)
GRASS = (0x79, 0xC0, 0x5A, 255)


def steve_front():
    """Steve standing facing you, 16x32: the front faces of each part with the skin's outer
    layer over it, the way the player model draws them."""
    skin = vanilla("entity/player/wide/steve.png")
    out = fill(CLEAR, 16, 32)
    parts = [  # (base u, v, overlay u, v, w, h, x, y)
        (8, 8, 40, 8, 8, 8, 4, 0),       # head, hat
        (20, 20, 20, 36, 8, 12, 4, 8),   # body, jacket
        (44, 20, 44, 36, 4, 12, 0, 8),   # right arm, on the viewer's left
        (36, 52, 52, 52, 4, 12, 12, 8),  # left arm
        (4, 20, 4, 36, 4, 12, 4, 20),    # right leg
        (20, 52, 4, 52, 4, 12, 8, 20),   # left leg
    ]
    for u, v, ou, ov, w, h, x, y in parts:
        paste(out, crop(skin, u, v, w, h), x, y)
        paste(out, crop(skin, ou, ov, w, h), x, y)
    return out


def outline(sprite, colour):
    """A one pixel rim round a sprite's silhouette, so it holds against the sky at 32px."""
    h, w = len(sprite), len(sprite[0])
    out = fill(CLEAR, w + 2, h + 2)
    for y in range(h + 2):
        for x in range(w + 2):
            inside = 0 <= y - 1 < h and 0 <= x - 1 < w and sprite[y - 1][x - 1][3]
            if inside:
                out[y][x] = sprite[y - 1][x - 1]
            elif any(0 <= y - 1 + dy < h and 0 <= x - 1 + dx < w and sprite[y - 1 + dy][x - 1 + dx][3]
                     for dy in (-1, 0, 1) for dx in (-1, 0, 1) if abs(dx) + abs(dy) == 1):
                out[y][x] = colour
    return out


def nine_slice(sprite, width, height, border):
    sw, sh = len(sprite[0]), len(sprite)
    out = fill(CLEAR, width, height)
    for y in range(height):
        sy = y if y < border else sh - (height - y) if y >= height - border else border + (y - border) % (sh - 2 * border)
        for x in range(width):
            sx = x if x < border else sw - (width - x) if x >= width - border else border + (x - border) % (sw - 2 * border)
            out[y][x] = sprite[sy][sx]
    return out


def ground(icon, horizon):
    grass = tint(vanilla("block/grass_block_top.png"), GRASS)
    for y in range(horizon, 128):
        for x in range(128):
            icon[y][x] = grass[(y // 2) % 16][(x // 2) % 16]


INK = (24, 20, 28, 255)
PANEL = (0xC6, 0xC6, 0xC6, 255)
LIGHT = (255, 255, 255, 255)
DARK = (0x55, 0x55, 0x55, 255)
BUTTON, GAP, MARGIN = 18, 2, 2

# Where the hearts sit, in icon pixels: either side of his head and shoulders, the higher ones
# further out, as a burst spreads while it climbs.
HEARTS = [(22, 70), (86, 66), (14, 46), (96, 44), (36, 52), (74, 50)]


def panel(names, highlighted):
    """A row of the emote grid: Pandorical's panel, light top-left and dark bottom-right, with
    a vanilla button for each emote, its sprite inset a pixel, the highlighted one hovered."""
    width = 2 * MARGIN + len(names) * BUTTON + (len(names) - 1) * GAP
    height = 2 * MARGIN + BUTTON
    out = fill(PANEL, width, height)
    rect(out, 0, 0, width, 1, LIGHT)
    rect(out, 0, 0, 1, height, LIGHT)
    rect(out, 0, height - 1, width, 1, DARK)
    rect(out, width - 1, 0, 1, height, DARK)
    for i, name in enumerate(names):
        face = "widget/button_highlighted.png" if name == highlighted else "widget/button.png"
        x = MARGIN + i * (BUTTON + GAP)
        paste(out, nine_slice(vanilla("gui/sprites/" + face), BUTTON, BUTTON, 3), x, MARGIN)
        paste(out, here(EMOTE % name), x + 1, MARGIN + 1)
    return out


def build_icon():
    icon = fill(SKY, 128, 128)
    ground(icon, 114)
    paste(icon, scale(outline(steve_front(), INK), 2), 47, 54)
    heart = scale(outline(vanilla("particle/heart.png"), INK), 2)
    for x, y in HEARTS:
        paste(icon, heart, x, y)
    row = scale(outline(panel(["love", "yes", "no"], "love"), INK), 2)
    paste(icon, row, (128 - len(row[0])) // 2, 0)
    return icon


if __name__ == "__main__":
    icon = build_icon()
    assert len(icon) == 128 and len(icon[0]) == 128, "mod menu icons are 128x128"
    write_png(OUT, icon)
