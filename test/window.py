"""Is a page in the window? `window.py make FILE.pdf` writes a page, red above and blue below. `window.py look SCREEN.bmp`
says if a picture of the screen, taken with that page open, has much of both."""
import struct, sys

if sys.argv[1] == "make":
    body = b"1 0 0 rg 0 300 600 300 re f 0 0 1 rg 0 0 600 300 re f"
    objs = [b"<</Type/Catalog/Pages 2 0 R>>", b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
            b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 600 600]/Contents 4 0 R>>",
            b"<</Length %d>>stream\n%s\nendstream" % (len(body), body)]
    pdf, at = b"%PDF-1.4\n", b"0000000000 65535 f \n"
    for i, o in enumerate(objs):
        at += b"%010d 00000 n \n" % len(pdf)
        pdf += b"%d 0 obj\n%s\nendobj\n" % (i + 1, o)
    pdf += b"xref\n0 5\n%strailer<</Size 5/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n" % (at, len(pdf))
    open(sys.argv[2], "wb").write(pdf)
else:
    b = open(sys.argv[2], "rb").read()
    start, w, h, bits = *struct.unpack_from("<I", b, 10), *struct.unpack_from("<ii", b, 18), *struct.unpack_from("<H", b, 28)
    step, h = bits // 8, abs(h)
    row = (w * step + 3) // 4 * 4
    seen = red = blue = 0
    # one of every 16 pixels; screens change the colours a little
    for y in range(0, h, 4):
        for x in range(0, w, 4):
            at = start + y * row + x * step
            B, G, R = b[at:at + 3]
            seen += 1
            red += R > 180 and G < 90 and B < 90
            blue += B > 180 and G < 90 and R < 90
    print(f"{w}x{h}: red {red / seen:.1%}, blue {blue / seen:.1%}")
    sys.exit(red < seen * 0.03 or blue < seen * 0.03)
