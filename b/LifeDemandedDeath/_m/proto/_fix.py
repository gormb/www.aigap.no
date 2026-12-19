p = r"C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\proto\reader.html"
s = open(p, "rb").read().decode("utf-8-sig")
out = bytearray()
for ch in s:
    try:
        out += ch.encode("cp1252")
    except UnicodeEncodeError:
        out.append(ord(ch))  # U+0080..U+009F control slots map 1:1 to their byte
fixed = out.decode("utf-8")
checks = {"\u25c0": fixed.count("\u25c0"), "\u25b6": fixed.count("\u25b6"), "\u266a": fixed.count("\u266a"),
          "\u2026": fixed.count("\u2026"), "\u23ee": fixed.count("\u23ee"), "\u23ed": fixed.count("\u23ed"),
          "\u23f8": fixed.count("\u23f8"), "\u201d": fixed.count("\u201d"), "\u201c": fixed.count("\u201c")}
open(p, "wb").write(fixed.encode("utf-8"))
open(r"C:\doc\www.aigap.no\b\LifeDemandedDeath\_m\proto\_fix.log", "w", encoding="ascii").write(repr(checks) + " len=" + str(len(fixed)) + " bad=" + str(fixed.count(chr(0xfffd))))

