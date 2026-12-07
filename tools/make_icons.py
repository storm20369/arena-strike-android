#!/usr/bin/env python3
"""Generate Android launcher icons from one square source PNG.

Usage: python3 tools/make_icons.py <source.png> <res-dir>

Writes, for every density:
  mipmap-<d>/ic_launcher.png
  mipmap-<d>/ic_launcher_round.png
  mipmap-<d>/ic_launcher_foreground.png   (adaptive icon layer, 108dp canvas)
and the adaptive icon descriptors:
  mipmap-anydpi-v26/ic_launcher.xml
  mipmap-anydpi-v26/ic_launcher_round.xml
  values/as_icon_bg.xml

Standard library only: no Pillow, no ImageMagick needed on the runner.
"""
import os
import struct
import sys
import zlib

DENSITIES = [("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)]
FOREGROUND = [("mdpi", 108), ("hdpi", 162), ("xhdpi", 216), ("xxhdpi", 324), ("xxxhdpi", 432)]
SAFE_FRACTION = 0.66  # adaptive icon content size, inside the 72dp/108dp safe zone


def read_png(path):
    data = open(path, "rb").read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("source is not a PNG (bad signature): %s" % path)
    pos = 8
    idat = b""
    w = h = ct = None
    while pos + 8 <= len(data):
        (ln,) = struct.unpack(">I", data[pos:pos + 4])
        typ = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + ln]
        if typ == b"IHDR":
            w, h, bd, ct, _comp, _filt, inter = struct.unpack(">IIBBBBB", chunk)
            if bd != 8 or ct not in (2, 6) or inter != 0:
                raise SystemExit("unsupported PNG (need 8-bit RGB/RGBA, no interlace): bd=%s ct=%s interlace=%s" % (bd, ct, inter))
        elif typ == b"IDAT":
            idat += chunk
        elif typ == b"IEND":
            break
        pos += 12 + ln
    raw = zlib.decompress(idat)
    bpp = 3 if ct == 2 else 4
    stride = w * bpp
    out = bytearray(h * stride)
    prev = bytearray(stride)
    p = 0
    for y in range(h):
        f = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if f == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 255
        elif f == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif f == 3:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 255
        elif f == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                pa = abs(b - c)
                pb = abs(a - c)
                pc = abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 255
        elif f != 0:
            raise SystemExit("bad PNG filter type %s on row %s" % (f, y))
        out[y * stride:(y + 1) * stride] = line
        prev = line
    if bpp == 3:
        rgba = bytearray(w * h * 4)
        for i in range(w * h):
            rgba[i * 4] = out[i * 3]
            rgba[i * 4 + 1] = out[i * 3 + 1]
            rgba[i * 4 + 2] = out[i * 3 + 2]
            rgba[i * 4 + 3] = 255
        return w, h, rgba
    return w, h, out


def resize(src, sw, sh, dw, dh):
    """Box-average downscale (nearest for upscale) of an RGBA buffer."""
    out = bytearray(dw * dh * 4)
    xs = [int(x * sw / dw) for x in range(dw + 1)]
    ys = [int(y * sh / dh) for y in range(dh + 1)]
    for y in range(dh):
        ya = ys[y]
        yb = max(ya + 1, ys[y + 1])
        for x in range(dw):
            xa = xs[x]
            xb = max(xa + 1, xs[x + 1])
            r = g = b = a = n = 0
            for yy in range(ya, yb):
                base = (yy * sw + xa) * 4
                for xx in range(xb - xa):
                    i = base + xx * 4
                    r += src[i]
                    g += src[i + 1]
                    b += src[i + 2]
                    a += src[i + 3]
                    n += 1
            j = (y * dw + x) * 4
            out[j] = r // n
            out[j + 1] = g // n
            out[j + 2] = b // n
            out[j + 3] = a // n
    return out


def write_png(path, w, h, rgba):
    raw = bytearray()
    stride = w * 4
    for y in range(h):
        raw.append(0)
        raw += rgba[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
           + chunk(b"IDAT", comp)
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    src_path, res = sys.argv[1], sys.argv[2]
    sw, sh, src = read_png(src_path)
    print("source: %sx%s" % (sw, sh))

    for dens, size in DENSITIES:
        d = os.path.join(res, "mipmap-" + dens)
        os.makedirs(d, exist_ok=True)
        icon = resize(src, sw, sh, size, size)
        write_png(os.path.join(d, "ic_launcher.png"), size, size, icon)
        write_png(os.path.join(d, "ic_launcher_round.png"), size, size, icon)
        print("  mipmap-%s/ic_launcher.png %spx" % (dens, size))

    for dens, canvas in FOREGROUND:
        d = os.path.join(res, "mipmap-" + dens)
        os.makedirs(d, exist_ok=True)
        inner = int(round(canvas * SAFE_FRACTION))
        content = resize(src, sw, sh, inner, inner)
        layer = bytearray(canvas * canvas * 4)
        off = (canvas - inner) // 2
        for y in range(inner):
            srow = y * inner * 4
            drow = ((y + off) * canvas + off) * 4
            layer[drow:drow + inner * 4] = content[srow:srow + inner * 4]
        write_png(os.path.join(d, "ic_launcher_foreground.png"), canvas, canvas, layer)
        print("  mipmap-%s/ic_launcher_foreground.png %spx" % (dens, canvas))

    anydpi = os.path.join(res, "mipmap-anydpi-v26")
    os.makedirs(anydpi, exist_ok=True)
    xml = ('<?xml version="1.0" encoding="utf-8"?>\n'
           '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
           '    <background android:drawable="@color/as_icon_bg" />\n'
           '    <foreground android:drawable="@mipmap/ic_launcher_foreground" />\n'
           '</adaptive-icon>\n')
    for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
        with open(os.path.join(anydpi, name), "w") as fh:
            fh.write(xml)
        print("  mipmap-anydpi-v26/" + name)

    values = os.path.join(res, "values")
    os.makedirs(values, exist_ok=True)
    with open(os.path.join(values, "as_icon_bg.xml"), "w") as fh:
        fh.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
                 '    <color name="as_icon_bg">#0B0F14</color>\n</resources>\n')
    print("  values/as_icon_bg.xml")


if __name__ == "__main__":
    main()
