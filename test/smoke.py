"""Builds a one-page PDF, draws it with the command and looks at the pixels."""
import hashlib, json, os, subprocess, sys, tempfile

body = b"1 0 0 rg 0 0 100 50 re f 0 0 1 rg 0 50 50 50 re f"
objs = [
    b"<</Type/Catalog/Pages 2 0 R>>",
    b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
    b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 100 100]/Contents 4 0 R>>",
    b"<</Length %d>>stream\n%s\nendstream" % (len(body), body),
]
pdf, at = b"%PDF-1.4\n", []
for i, o in enumerate(objs):
    at.append(len(pdf))
    pdf += b"%d 0 obj\n%s\nendobj\n" % (i + 1, o)
xref = len(pdf)
pdf += b"xref\n0 5\n0000000000 65535 f \n" + b"".join(b"%010d 00000 n \n" % a for a in at)
pdf += b"trailer<</Size 5/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF" % xref

with tempfile.TemporaryDirectory() as d:
    # the second file has lost its cross-reference table
    for name, data in (("good", pdf), ("cut", pdf[:xref])):
        src = os.path.join(d, name + ".pdf")
        open(src, "wb").write(data)
        out = subprocess.run([sys.argv[1], src, "200", os.path.join(d, name), "1"], capture_output=True, timeout=30, check=True)
        steps = [json.loads(l) for l in out.stdout.splitlines()]
        assert steps[-1]["px"] == [200, 200], steps
        px = open(os.path.join(d, name + "_p1.ppm"), "rb").read()[-200 * 200 * 3:]
        look = lambda x, y: tuple(px[(y * 200 + x) * 3:][:3])
        assert (look(50, 50), look(150, 50), look(100, 150)) == ((0, 0, 255), (255, 255, 255), (255, 0, 0))

    # scans of one colour, made smaller, whose edges cover three quarters of a pixel: white stays white, and black is faded once
    for space, sample, edge in ((b"Gray", b"\xff", 255), (b"RGB", b"\xff" * 3, 255), (b"Gray", b"\0", 64), (b"RGB", b"\0" * 3, 64)):
        scan, page = sample * 400 * 400, os.path.join(d, "scan.pdf")
        place = b"q 50.5 0 0 50.5 20.25 20.25 cm /I Do Q"
        open(page, "wb").write(b"%%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
            b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 100 100]/Contents 4 0 R/Resources<</XObject<</I 5 0 R>>>>>>endobj\n"
            b"4 0 obj<</Length %d>>stream\n%s\nendstream endobj\n5 0 obj<</Type/XObject/Subtype/Image/Width 400/Height 400/BitsPerComponent 8"
            b"/ColorSpace/Device%s/Length %d>>stream\n%s\nendstream endobj\ntrailer<</Root 1 0 R>>" % (len(place), place, space, len(scan), scan))
        subprocess.run([sys.argv[1], page, "100", os.path.join(d, "scan"), "1"], capture_output=True, timeout=30, check=True)
        got = open(os.path.join(d, "scan_p1.ppm"), "rb").read()[-100 * 100 * 3:]
        for x, y in ((20, 50), (70, 50), (50, 29), (50, 79)):       # left, right, top and bottom
            assert all(abs(v - edge) < 2 for v in got[(y * 100 + x) * 3:][:3]), (space, sample[0], x, y, got[(y * 100 + x) * 3:][:3])

    # a password that is not needed changes nothing
    out = subprocess.run([sys.argv[1], "--password", "x", src, "200", os.path.join(d, "open"), "1"], capture_output=True, timeout=30, check=True)
    assert "parcial" not in out.stdout.decode() and open(os.path.join(d, "open_p1.ppm"), "rb").read().endswith(px)

    # a document with a password (RC4 of 40 bits), without it, in the arguments and in the environment
    def rc4(key, data):
        s, j, i, out = list(range(256)), 0, 0, bytearray()
        for k in range(256):
            j = (j + s[k] + key[k % len(key)]) % 256
            s[k], s[j] = s[j], s[k]
        j = 0
        for c in data:
            i = (i + 1) % 256
            j = (j + s[i]) % 256
            s[i], s[j] = s[j], s[i]
            out.append(c ^ s[(s[i] + s[j]) % 256])
        return bytes(out)
    pad = bytes.fromhex("28BF4E5E4E758A4164004E56FFFA01082E2E00B6D0683E802F0CA9FE6453697A")
    key = hashlib.md5((b"secret" + pad)[:32] + bytes(32) + bytes([252, 255, 255, 255]) + b"id").digest()[:5]
    locked = pdf[:xref].replace(body, rc4(hashlib.md5(key + bytes([4, 0, 0, 0, 0])).digest()[:10], body))
    locked += b"trailer<</Root 1 0 R/ID[(id)(id)]/Encrypt<</Filter/Standard/V 1/R 2/P -4/O<%s>/U<%s>>>>>" % (b"00" * 32, rc4(key, pad).hex().encode())
    open(os.path.join(d, "locked.pdf"), "wb").write(locked)
    for flag, word, opens in ([], "", False), (["--password", "secret"], "", True), ([], "secret", True), (["--password", "secret"], "other", True):
        out = subprocess.run([sys.argv[1], *flag, os.path.join(d, "locked.pdf"), "200", os.path.join(d, "locked"), "1"], capture_output=True, timeout=30, check=True, env={**os.environ, "SANGUINA_PASSWORD": word})
        assert open(os.path.join(d, "locked_p1.ppm"), "rb").read().endswith(px) == opens and ("parcial" in out.stdout.decode()) != opens

    # with the times of each part: the same page, and a file that says where they went
    def timed(profile):
        out = subprocess.run([sys.argv[1], "--profile", profile, src, "200", os.path.join(d, "timed"), "1"], capture_output=True, timeout=30, check=True)
        now = os.path.join(d, "timed_p1.ppm")
        assert open(now, "rb").read() == open(os.path.join(d, name + "_p1.ppm"), "rb").read()
        os.remove(now)
        return out.stderr.decode()
    prof = os.path.join(d, "prof.txt")
    assert timed(prof) == "" and timed(prof) == ""     # a second one takes the place of the first
    why = open(prof).read()
    assert "Summary" in why and "What holds it up most" in why and src not in why
    why = json.loads(why.splitlines()[-1])
    assert abs(sum(p["held"] for p in why["parts"].values()) - why["wall_ms"]) < 0.1
    # the page is drawn too when there is nowhere to write, and nothing else is written over
    assert "could not be written" in timed(os.path.join(d, "nowhere", "prof.txt"))
    assert "not a profile" in timed(src) and open(src, "rb").read() == data
print("ok")
