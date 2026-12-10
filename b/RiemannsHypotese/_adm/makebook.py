# -*- coding: utf-8 -*-
"""Build b/RiemannsHypotese/RiemannsHypotese.pdf from the ABook blank template.

Run from this folder:  python makebook.py
Content lives in content.py; the source excerpts are read live from the grh-lean clone.

Layout follows LifeDemandedDeath: Norwegian left half, English right half, and the
five analytical slots as sub chapters under each of the eight parts. Fonts encode the
aigap tiers (Garamond = common, EB Garamond = premium, Calibri = free); the last four
pages of ABook.pdf are appended as the template block the aigap pipeline looks for.
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import urllib.request

import pymupdf

import compose

BOOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # b/RiemannsHypotese


def _verified_ok():
    """True only when the CI lake run produced real receipts (V2/V8/V9 PASS)."""
    import json
    here = os.path.dirname(os.path.abspath(__file__))
    vd = os.path.join(here, "verified")
    try:
        meta = json.load(open(os.path.join(vd, "meta.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return (meta.get("success") is True
            and os.path.isfile(os.path.join(vd, "build.txt"))
            and os.path.isfile(os.path.join(vd, "axioms.txt"))
            and os.path.isfile(os.path.join(vd, "comparator.txt")))


def _repo():
    try:
        top = subprocess.check_output(["git", "rev-parse", "--show-toplevel"],
                                      stderr=subprocess.DEVNULL).decode().strip()
        if top:
            return top
    except Exception:
        pass
    return os.path.dirname(os.path.dirname(BOOK))


REPO = _repo()
OUT_PDF = os.path.join(BOOK, "RiemannsHypotese.pdf")
ABOOK = os.path.join(REPO, "b", "ABook", "ABook.pdf")
# Upstream source: the developer's own clone when it is there, else the copy vendored
# under _adm/upstream (so the build also runs on CI, where the clone does not exist).
SRC = next((p for p in (os.environ.get("GRH_SRC"), r"D:\doc\grh-lean\grh-compact",
                        os.path.join(BOOK, "_adm", "upstream"))
            if p and os.path.isdir(p)), os.path.join(BOOK, "_adm", "upstream"))
TMP = tempfile.gettempdir()
FONTDIR = os.path.join(TMP, "aigap-fonts")

# ------------------------------------------------------------------ geometry
PW, PH = 595.0, 419.0
NO_X, EN_X = 27.9, 325.5           # left margin of each half
NO_CX, EN_CX = 148.8, 446.5        # centre of each half (titles)
MAXW = 257.0                       # usable width of a half
BODY, LEAD, PGAP = 10.0, 13.8, 27.6
CODE, CLEAD = 8.0, 15.4            # > 1.9*CODE so each code line extracts as its own paragraph
TITLE = 16.0
CHAP_Y, SUB_Y = 185.9, 43.3
TOP_BODY, AFTER_CHAP, AFTER_SUB, BOTTOM = 37.7, 219.3, 75.0, 404.0

SLOT_NO = {"concepts": "Begreper og definisjoner", "supporting": "Støttende lemmaer",
           "intermediate": "Mellomliggende teoremer", "main": "Hovedresultater",
           "deps": "Avhengigheter til tidligere kapitler"}
SLOT_EN = {"concepts": "Concepts and definitions", "supporting": "Supporting lemmas",
           "intermediate": "Intermediate theorems", "main": "Main results",
           "deps": "Dependencies on earlier chapters"}

# ------------------------------------------------------------------ fonts
# The tier is read from the font name embedded in the PDF (see aigap sync-books.py):
#   Garamond = common (in every edition) · EB Garamond = premium · Calibri = free.
# Windows Garamond/Calibri are used when present; otherwise the OFL fonts EB Garamond
# (common and premium) and Carlito (free) are fetched from Google Fonts and renamed to
# the tier names with fontTools, so the build also runs on CI.
_GF = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
_WINDOWS = {"Garamond": "GARA.TTF", "Garamond-Italic": "GARAIT.TTF",
            "Calibri": "calibri.ttf", "Calibri-Italic": "calibrii.ttf"}
_TIER_NAME = {"common": ("Garamond", "Garamond-Italic"),
              "prem": ("EBGaramond-Regular", "EBGaramond-Italic"),
              "free": ("Calibri", "Calibri-Italic")}
_OFL = {"Garamond": ("ebgaramond/EBGaramond%5Bwght%5D.ttf", "EBGaramond[wght].ttf"),
        "Garamond-Italic": ("ebgaramond/EBGaramond-Italic%5Bwght%5D.ttf", "EBGaramond-Italic[wght].ttf"),
        "EBGaramond-Regular": ("ebgaramond/EBGaramond%5Bwght%5D.ttf", "EBGaramond[wght].ttf"),
        "EBGaramond-Italic": ("ebgaramond/EBGaramond-Italic%5Bwght%5D.ttf", "EBGaramond-Italic[wght].ttf"),
        "Calibri": ("carlito/Carlito-Regular.ttf", "Carlito-Regular.ttf"),
        "Calibri-Italic": ("carlito/Carlito-Italic.ttf", "Carlito-Italic.ttf")}
_font_cache = {}


def _download(url, name):
    os.makedirs(FONTDIR, exist_ok=True)
    dst = os.path.join(FONTDIR, name)
    if not os.path.isfile(dst) or os.path.getsize(dst) < 1024:
        with urllib.request.urlopen(url, timeout=60) as r, open(dst, "wb") as fh:
            shutil.copyfileobj(r, fh)
    return dst


def _rename(src, name):
    """Re-embed an OFL font under the aigap tier name (fontTools, name table only)."""
    dst = os.path.join(FONTDIR, "tier-" + name + ".ttf")
    if os.path.isfile(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
        return dst
    from fontTools.ttLib import TTFont
    fam, sub = name.split("-")[0], ("Italic" if "Italic" in name else "Regular")
    f = TTFont(src)
    for rec in f["name"].names:
        try:
            rec.string = {1: fam, 2: sub, 4: name.replace("-", " "), 6: name,
                          16: fam, 17: sub}.get(rec.nameID, rec.toUnicode())
        except Exception:
            rec.string = rec.toUnicode()
    f.save(dst)
    return dst


def _font_path(tier, italic):
    name = _TIER_NAME[tier][1 if italic else 0]
    # default is the OFL fonts (EB Garamond + Carlito) so local and CI agree byte for byte;
    # AIGAP_LOCAL=1 uses the Windows Garamond/Calibri when they are installed.
    if os.name == "nt" and os.environ.get("AIGAP_LOCAL"):
        p = os.path.join(r"C:\Windows\Fonts", _WINDOWS[name])
        if os.path.isfile(p):
            return p
    url, fname = _OFL[name]
    return _rename(_download(_GF + url, fname), name)


def font(tier, lang):
    """Regular font for Norwegian, italic for English - as in LifeDemandedDeath."""
    key = (tier, lang)
    if key not in _font_cache:
        _font_cache[key] = pymupdf.Font(fontfile=_font_path(tier, lang == "en"))
    return _font_cache[key]


_DASHES = str.maketrans({"\u2012": "-", "\u2013": "-", "\u2014": "-", "\u2015": "-"})
_SPACES = str.maketrans({c: " " for c in "\u00a0\u2002\u2003\u2007\u2009\u200a\u202f"})
_INVISIBLE = dict.fromkeys(map(ord, "\u00ad\u200b\u200c\u200d\ufeff"))


def sanitize(s):
    """Garamond lacks U+1D400-U+1D7FF (math alphanumerics: U, B, z, G, F...).
    NFKD turns each into its plain base letter, which the font does render.
    Long dashes become a plain hyphen, exotic spaces a plain space, and soft/invisible
    breakers are dropped, so no title or paragraph can be split by a character that is
    not a real space."""
    s = "".join(unicodedata.normalize("NFKD", c) if 0x1D400 <= ord(c) <= 0x1D7FF else c
                for c in s)
    return s.translate(_DASHES).translate(_SPACES).translate(_INVISIBLE)


def wrap(f, text, size, maxw=MAXW):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if cur and f.text_length(t, size) > maxw:
            lines.append(cur)
            cur = word
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


def code_width(fa, fb, text, size=CODE):
    """Width of a code line in the wider of the two half-page fonts."""
    return max(fa.text_length(text, size), fb.text_length(text, size))


def wrap_code(fa, fb, line, size=CODE, maxw=MAXW):
    """Break one code or @auto preview line into as many lines as a half page needs.
    The leading indent is kept, and continuation lines hang four spaces deeper, so a
    wrapped preview still reads as one entry instead of crossing into the other half."""
    indent = line[:len(line) - len(line.lstrip())]
    hang = indent + "    "
    words = line.split()
    if not words:
        return [line]
    lines, cur = [], ""
    for word in words:
        cand = (cur + " " + word).strip()
        pre = indent if not lines else hang
        if cur and code_width(fa, fb, pre + cand, size) > maxw:
            lines.append(pre + cur)
            cur = word
        else:
            cur = cand
    lines.append((indent if not lines else hang) + cur)
    return lines


# ------------------------------------------------------------------ source excerpts
def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def _statement(lines, needle):
    for i, l in enumerate(lines):
        if needle in l:
            out = []
            for j in range(i, min(len(lines), i + 5)):
                out.append(lines[j])
                if ":=" in lines[j]:
                    break
            return "\n".join(out)
    return ""


def excerpts():
    nm = read(os.path.join(SRC, "src", "New", "Main.lean")).split("\n")
    i = next(k for k, l in enumerate(nm) if l.startswith("/-!"))
    j = next(k for k in range(i, len(nm)) if nm[k].strip().endswith("-/"))
    return {
        "statements": read(os.path.join(SRC, "src", "Statements.lean")).rstrip(),
        "main": read(os.path.join(SRC, "src", "Main.lean")).rstrip(),
        "header": "\n".join(nm[i:min(j + 1, i + 14)]),
        "star": _statement(nm, "lemma star_inequality"),
        "grh": _statement(nm, "lemma New.grh"),
        "printaxioms": read(os.path.join(SRC, "scripts", "PrintAxioms.lean")).rstrip(),
        "comparator": read(os.path.join(SRC, "comparator.json")).rstrip(),
        "challenge": read(os.path.join(SRC, "Challenge.lean")).rstrip(),
    }


# ------------------------------------------------------------------ builder
class Builder:
    def __init__(self):
        self.doc = pymupdf.open()
        self.page = None
        self.tw = None
        self.y = {"no": TOP_BODY, "en": TOP_BODY}

    def _flush(self):
        if self.tw is not None:
            self.tw.write_text(self.page)
            self.tw = None

    def new_page(self, y=TOP_BODY):
        self._flush()
        self.page = self.doc.new_page(width=PW, height=PH)
        self.tw = pymupdf.TextWriter(self.page.rect)
        self.y = {"no": y, "en": y}

    def draw_c(self, lang, x, y, text, size, tier="common"):
        text = sanitize(text)
        f = font(tier, lang)
        for i, ln in enumerate(wrap(f, text, size)):
            self.tw.append((x - f.text_length(ln, size) / 2, y + i * size * 1.15), ln,
                           font=f, fontsize=size)

    def draw_l(self, lang, x, y, text, size, lead, tier="common"):
        text = sanitize(text)
        f = font(tier, lang)
        for ln in wrap(f, text, size):
            self.tw.append((x, y), ln, font=f, fontsize=size)
            y += lead
        return y

    def height(self, text, size, lead, tier, lang):
        return len(wrap(font(tier, lang), text, size)) * lead

    def _need(self, h):
        if max(self.y["no"], self.y["en"]) + h > BOTTOM:
            self.new_page()

    def cover(self):
        self.new_page()
        self.draw_c("no", NO_CX, 54.7, "Riemannhypotesen", 30)
        self.draw_c("en", EN_CX, 52.9, "Riemann Hypothesis", 30)
        self.draw_c("no", NO_CX, 92, "Systemstøtte for beviset i Lean 4", 12)
        self.draw_c("en", EN_CX, 92, "System support for the proof in Lean 4", 12)
        self.draw_l("no", NO_X, 150,
                    "Beviset for Riemannhypotesen og den generaliserte Riemannhypotesen for "
                    "Dirichlet-L-funksjoner, i Lean 4. 76 000 linjer i den kompakte utgaven, inndelt i "
                    "åtte deler.", BODY, LEAD)
        self.draw_l("en", EN_X, 150,
                    "The proof of the Riemann Hypothesis and the Generalized Riemann Hypothesis for "
                    "Dirichlet L-functions, in Lean 4. 76,000 lines in the compact edition, arranged in "
                    "eight parts.", BODY, LEAD)
        self.draw_l("no", NO_X, 250,
                    "Kilde: github.com/lsernau/grh-lean (grh-compact). Apache 2.0, Copyright 2026 "
                    "Anthropic, PBC. Beviset er Levent Alpöges, med Claude.", BODY - 1.5, 12.4)
        self.draw_l("en", EN_X, 250,
                    "Source: github.com/lsernau/grh-lean (grh-compact). Apache 2.0, Copyright 2026 "
                    "Anthropic, PBC. The proof is Levent Alpöge's, with Claude.", BODY - 1.5, 12.4)
        if not _verified_ok():
            self.draw_l("no", NO_X, 300,
                        "⚠ Verifikasjonsrapport mangler: Lean-bygget (lake build) kjøres i CI. "
                        "Aksiomrevisjon og comparator-resultater vises i Del VIII når kjøringen "
                        "er fullført.", BODY - 1.5, 12.4)
            self.draw_l("en", EN_X, 300,
                        "⚠ Verification report pending: the Lean build (lake build) runs in CI. "
                        "The axiom audit and comparator results appear in Part VIII once the run "
                        "has completed.", BODY - 1.5, 12.4)
        self._flush()

    def content(self, parts):
        for part in parts:
            self.new_page()
            self.draw_c("no", NO_CX, CHAP_Y, part["no"], TITLE)
            self.draw_c("en", EN_CX, CHAP_Y, part["en"], TITLE)
            self.y = {"no": AFTER_CHAP, "en": AFTER_CHAP}
            if part.get("lede"):
                self.paragraph("no", part["lede"][0])
                self.paragraph("en", part["lede"][1])
            for key, (n, e, code) in part["slots"].items():
                self.new_page(SUB_Y)
                self.draw_c("no", NO_CX, SUB_Y, SLOT_NO[key], TITLE)
                self.draw_c("en", EN_CX, SUB_Y, SLOT_EN[key], TITLE)
                self.y = {"no": AFTER_SUB, "en": AFTER_SUB}
                self.paragraph("no", n)
                self.paragraph("en", e)
                if code:
                    self.code_block(code)
                    self.y["no"] += PGAP
                    self.y["en"] += PGAP
                if key == "main" and part.get("prem"):
                    self.paragraph("no", part["prem"][0], tier="prem")
                    self.paragraph("en", part["prem"][1], tier="prem")
                if key == "concepts" and part.get("free"):
                    self.paragraph("no", part["free"][0], tier="free")
                    self.paragraph("en", part["free"][1], tier="free")
        self._flush()

    def paragraph(self, lang, text, tier="common"):
        if not text:
            return
        x = NO_X if lang == "no" else EN_X
        for bi, blk in enumerate(b for b in text.strip().split("\n\n") if b.strip()):
            blk = sanitize(" ".join(blk.split()))
            h = self.height(blk, BODY, LEAD, tier, lang) + (PGAP if bi else 0)
            self._need(h)
            y = self.y[lang] + (PGAP if bi else 0)
            self.y[lang] = self.draw_l(lang, x, y, blk, BODY, LEAD, tier)

    def code_block(self, code):
        fn, fe = font("common", "no"), font("common", "en")
        out = []
        for ln in sanitize(code.strip("\n")).split("\n"):
            if not ln.strip() or code_width(fn, fe, ln) <= MAXW:
                out.append(ln)
            else:
                out.extend(wrap_code(fn, fe, ln))
        self._need(len(out) * CLEAD + PGAP)
        y = max(self.y["no"], self.y["en"]) + PGAP / 2
        for ln in out:
            self.tw.append((NO_X, y), ln if ln.strip() else " ", font=fn, fontsize=CODE)
            self.tw.append((EN_X, y), ln if ln.strip() else " ", font=fe, fontsize=CODE)
            y += CLEAD
        self.y = {"no": y, "en": y}


def extract(pdf):
    """Four .md sidecars, four edition PDFs and the poster .jpg - the repo's own
    pipeline (sync-books.py) so a variant gets exactly the usual shape."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "sync_books", os.path.join(REPO, ".github", "scripts", "sync-books.py"))
    sb = importlib.util.module_from_spec(spec)
    cwd = os.getcwd()
    os.chdir(REPO)                       # sync-books.py runs `git rev-parse` at import
    try:
        spec.loader.exec_module(sb)
        sb.extract(pdf)
    finally:
        os.chdir(cwd)
    doc = pymupdf.open(pdf)
    p1 = doc[0]
    pix = p1.get_pixmap(clip=pymupdf.Rect(0, 0, p1.rect.width / 2, p1.rect.height), dpi=95)
    pix.save(os.path.join(BOOK, "RiemannsHypotese.jpg"), jpg_quality=82)
    doc.close()


def main():
    HERE = os.path.dirname(os.path.abspath(__file__))
    r = subprocess.run([sys.executable, os.path.join(HERE, "verify.py"), "--strict"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout + r.stderr)
        sys.exit(f"makebook: verify.py failed ({r.returncode}); refusing to build")
    b = Builder()
    b.cover()
    b.content(compose.parts())
    b._flush()
    content_pages = b.doc.page_count - 1
    tpl = pymupdf.open(ABOOK)
    b.doc.insert_pdf(tpl, from_page=0, to_page=tpl.page_count - 1)  # 4 template pages at the end
    tpl.close()
    b.doc.set_metadata({"title": "Riemannhypotesen; The Riemann Hypothesis",
                        "author": "Levent Alpöge, with Claude; systemstøtte by aigap.no"})
    # Deterministic /ID: write both trailer elements ourselves and tell save() not
    # to regenerate them, so two builds of the same sources produce identical bytes.
    doc_id = hashlib.md5(b"riemann-verified-2026").hexdigest()
    b.doc.xref_set_key(-1, "ID", "[<%s> <%s>]" % (doc_id, doc_id))
    os.makedirs(BOOK, exist_ok=True)
    b.doc.save(OUT_PDF, garbage=4, deflate=True, no_new_id=True)
    b.doc.close()
    doc = pymupdf.open(OUT_PDF)
    fonts = {}
    for p in range(doc.page_count):
        for blk in doc[p].get_text("dict")["blocks"]:
            if blk.get("type") == 0:
                for l in blk["lines"]:
                    for s in l["spans"]:
                        if s["text"].strip():
                            fonts[s["font"]] = fonts.get(s["font"], 0) + 1
    print(f"pages: {doc.page_count} (content pages: {content_pages})")
    print("fonts:", fonts)
    print("wrote", OUT_PDF)

    extract(OUT_PDF)


if __name__ == "__main__":
    main()
