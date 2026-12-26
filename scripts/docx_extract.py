"""
DOCX Branch Step 2: Zero-external-dependency structured extractor for .docx files.

Capabilities:
1. Parses Word XML (`word/document.xml`, relationships) preserving paragraphs,
   tables, superscripts/subscripts, Symbol/MT Extra font runs, embedded PNG/JPEG
   images, and DrawingML/VML figure markers.
2. Dual Formula-to-LaTeX Engine:
   - Word native OMML (`m:oMath`) -> LaTeX
   - MathType OLE (`word/embeddings/oleObject*.bin` -> CFBF -> `Equation Native`
     -> MTEF v5 binary stream) -> LaTeX
3. Extracts native bitmap figures (`word/media/*.png|jpg`) cleanly to disk so
   single-bitmap figures can be reused losslessly without cropping.
4. Outputs readable Markdown + structured JSON drafts per source document under
   `workspaces/<book_id>/docx_draft/`.
"""
import argparse
import json
import os
import re
import struct
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "o": "urn:schemas-microsoft-com:office:office",
    "v": "urn:schemas-microsoft-com:vml",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
}

# ============================================================================
# 1. Pure-Python CFBF OLE Reader -> Equation Native -> MTEF v5 -> LaTeX
# ============================================================================

_GDI_PS = r"""
Add-Type -AssemblyName System.Drawing
$inp=$args[0]; $outp=$args[1]
$mf=New-Object System.Drawing.Imaging.Metafile($inp)
$b=$mf.GetBounds([ref][System.Drawing.GraphicsUnit]::Pixel)
$scale=1400.0/[Math]::Max($b.Width,$b.Height)
$W=[Math]::Max(10,[int]($b.Width*$scale)); $H=[Math]::Max(10,[int]($b.Height*$scale))
$bmp=New-Object System.Drawing.Bitmap($W,$H)
$g=[System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::White)
$g.SmoothingMode=[System.Drawing.Drawing2D.SmoothingMode]::HighQuality
$g.InterpolationMode=[System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$rect=New-Object System.Drawing.RectangleF(0,0,$W,$H)
$g.DrawImage($mf,$rect)
$g.Dispose(); $mf.Dispose()
$bmp.Save($outp,[System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()
"""


def _render_wmf_via_gdi(data: bytes, suffix: str):
    """Render WMF/EMF via Windows GDI+ (faithful playback). PIL's WMF renderer
    garbles many MathType previews (ExtTextOut DXArray scaling), so prefer GDI+
    on win32 and fall back to PIL on any failure."""
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        inp = os.path.join(td, "in" + (suffix or ".wmf"))
        outp = os.path.join(td, "out.png")
        ps1 = os.path.join(td, "render.ps1")
        with open(inp, "wb") as f:
            f.write(data)
        with open(ps1, "w", encoding="utf-8") as f:
            f.write(_GDI_PS)
        r = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1, inp, outp],
            capture_output=True, timeout=180,
        )
        if r.returncode != 0 or not os.path.exists(outp):
            raise RuntimeError(f"GDI+ render failed rc={r.returncode}: {r.stderr[:200]!r}")
        from PIL import Image
        with Image.open(outp) as im:
            return im.convert("RGB").copy()


def render_original_media(data: bytes):
    """Render original media, retaining WMF's declared coordinate extent."""
    import io
    from PIL import Image
    _fmt = None
    try:
        _probe = Image.open(io.BytesIO(data))
        _fmt = _probe.format
        _probe.close()
    except Exception:
        _fmt = None
    if _fmt in ('WMF', 'EMF'):
        try:
            return _render_wmf_via_gdi(data, '.emf' if _fmt == 'EMF' else '.wmf')
        except Exception:
            pass
    if data[:6] in (b'\x01\x00\x09\x00\x00\x03', b'\x02\x00\x09\x00\x00\x03'):
        position=18;origin=(0,0);extent=None
        while position+6<=len(data):
            words,function=struct.unpack_from('<IH',data,position)
            if words<3 or position+words*2>len(data):break
            if function==0x020B:origin=struct.unpack_from('<hh',data,position+6)
            if function==0x020C:extent=struct.unpack_from('<hh',data,position+6)
            position+=words*2
        if extent:
            y,x=origin;h,w=extent
            header=struct.pack('<IHhhhhHI',0x9AC6CDD7,0,min(x,x+w),min(y,y+h),max(x,x+w),max(y,y+h),1440,0)
            checksum=0
            for word in struct.unpack('<10H',header):checksum^=word
            data=header+struct.pack('<H',checksum)+data
    with Image.open(io.BytesIO(data)) as original:
        if original.format in ('WMF','EMF'):
            dpi=min(288,max(24,int(2400*72/max(original.size))))
            original.load(dpi=dpi)
        rgba=original.convert('RGBA')
        return Image.alpha_composite(Image.new('RGBA',rgba.size,'white'),rgba).convert('RGB')

def parse_ole_streams(data: bytes) -> dict[str, bytes]:
    if len(data) < 512 or data[:8] != b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        return {}
    sector_shift = struct.unpack_from("<H", data, 30)[0]
    mini_shift = struct.unpack_from("<H", data, 32)[0]
    sec_size = 1 << sector_shift
    mini_size = 1 << mini_shift
    dir_start = struct.unpack_from("<I", data, 48)[0]
    mini_cutoff = struct.unpack_from("<I", data, 56)[0]
    minifat_start = struct.unpack_from("<I", data, 60)[0]
    difat_start = struct.unpack_from("<I", data, 68)[0]
    difat_count = struct.unpack_from("<I", data, 72)[0]

    difat = [s for s in struct.unpack_from("<109I", data, 76) if s < 0xFFFFFFFA]
    cur_d = difat_start
    for _ in range(difat_count):
        if cur_d >= 0xFFFFFFFA:
            break
        off = (cur_d + 1) * sec_size
        vals = struct.unpack_from(f"<{sec_size // 4}I", data, off)
        difat.extend(s for s in vals[:-1] if s < 0xFFFFFFFA)
        cur_d = vals[-1]

    fat = []
    for s in difat:
        off = (s + 1) * sec_size
        if off + sec_size <= len(data):
            fat.extend(struct.unpack_from(f"<{sec_size // 4}I", data, off))

    def read_chain(start: int) -> bytes:
        out = bytearray()
        cur = start
        seen = set()
        while 0 <= cur < len(fat) and cur < 0xFFFFFFFA and cur not in seen:
            seen.add(cur)
            off = (cur + 1) * sec_size
            out.extend(data[off : off + sec_size])
            cur = fat[cur]
        return bytes(out)

    dir_bytes = read_chain(dir_start)
    entries = []
    for i in range(0, len(dir_bytes), 128):
        e = dir_bytes[i : i + 128]
        if len(e) < 128:
            break
        nlen = struct.unpack_from("<H", e, 64)[0]
        if nlen < 2 or nlen > 64:
            continue
        name = e[: nlen - 2].decode("utf-16le", errors="ignore")
        etype = e[66]
        start_sec = struct.unpack_from("<I", e, 116)[0]
        size = struct.unpack_from("<I", e, 120)[0]
        entries.append((name, etype, start_sec, size))

    roots = [e for e in entries if e[1] == 5]
    if not roots:
        return {}
    mini_stream = read_chain(roots[0][2])[: roots[0][3]]
    minifat = []
    if minifat_start < 0xFFFFFFFA:
        mf_bytes = read_chain(minifat_start)
        minifat = list(struct.unpack_from(f"<{len(mf_bytes) // 4}I", mf_bytes, 0))

    def read_mini(start: int, size: int) -> bytes:
        out = bytearray()
        cur = start
        seen = set()
        while 0 <= cur < len(minifat) and cur < 0xFFFFFFFA and cur not in seen:
            seen.add(cur)
            off = cur * mini_size
            out.extend(mini_stream[off : off + mini_size])
            cur = minifat[cur]
        return bytes(out[:size])

    res = {}
    for name, etype, start_sec, size in entries:
        if etype == 2:
            res[name] = read_mini(start_sec, size) if size < mini_cutoff else read_chain(start_sec)[:size]
    return res


MTCODE_MAP = {
    0xFE35: "⌢",
    0x00B0: r"^\circ",
    0x00B1: r"\pm ",
    0x00D7: r"\times ",
    0x00F7: r"\div ",
    0x2013: "-",
    0x2014: "-",
    0x2026: r"\ldots ",
    0x2032: "'",
    0x2033: "''",
    0x2212: "-",
    0x2219: r"\cdot ",
    0x221A: r"\sqrt",
    0x221E: r"\infty ",
    0x2220: r"\angle ",
    0x2225: r"\parallel ",
    0x2227: r"\land ",
    0x2228: r"\lor ",
    0x2229: r"\cap ",
    0x222A: r"\cup ",
    0x2234: r"\therefore ",
    0x2235: r"\because ",
    0x223C: r"\sim ",
    0x2245: r"\cong ",
    0x2248: r"\approx ",
    0x2260: r"\neq ",
    0x2261: r"\equiv ",
    0x2264: r"\le ",
    0x2265: r"\ge ",
    0x22A5: r"\perp ",
    0x22C5: r"\cdot ",
    0x25B3: r"\triangle ",
    0x03B1: r"\alpha ",
    0x03B2: r"\beta ",
    0x03B3: r"\gamma ",
    0x03B4: r"\delta ",
    0x03B8: r"\theta ",
    0x03C0: r"\pi ",
    0x03C6: r"\phi ",
    0x03A9: r"\Omega ",
    0x0394: r"\Delta ",
    0xEB01: " ",
    0xEB02: " ",
    0xEB04: " ",
    0xEB05: " ",
    0xEB08: " ",
    0xEF00: " ",
    0xEF01: " ",
    0xEF02: " ",
    0xEF04: " ",
    0xEF05: " ",
    0xEF08: " ",
}


class MTEF5Parser:
    """Minimal, resilient MTEF v5 binary parser -> LaTeX string."""

    def __init__(self, buf: bytes):
        self.buf = buf
        self.pos = 0
        self.n = len(buf)
        self.uncertain = False

    def u8(self) -> int:
        if self.pos >= self.n:
            raise EOFError()
        v = self.buf[self.pos]
        self.pos += 1
        return v

    def u16(self) -> int:
        if self.pos + 2 > self.n:
            raise EOFError()
        v = struct.unpack_from("<H", self.buf, self.pos)[0]
        self.pos += 2
        return v

    def i16(self) -> int:
        if self.pos + 2 > self.n:
            raise EOFError()
        v = struct.unpack_from("<h", self.buf, self.pos)[0]
        self.pos += 2
        return v

    def cstr(self) -> str:
        start = self.pos
        while self.pos < self.n and self.buf[self.pos] != 0:
            self.pos += 1
        s = self.buf[start : self.pos].decode("latin1", errors="ignore")
        if self.pos < self.n:
            self.pos += 1
        return s

    def read_signed_int(self) -> int:
        b = self.u8()
        if b == 0xFF:
            return self.i16()
        return b - 128

    def read_unsigned_int(self) -> int:
        b = self.u8()
        if b == 0xFF:
            return self.u16()
        return b

    def skip_nudge(self):
        dx = self.u8()
        dy = self.u8()
        if dx == 128 and dy == 128:
            self.i16()
            self.i16()

    def parse(self) -> tuple[str, bool]:
        if self.n < 6:
            return "", True
        ver = self.u8()
        if ver != 5:
            return "", True
        _platform = self.u8()
        _product = self.u8()
        _prod_ver = self.u8()
        _prod_subver = self.u8()
        _app_key = self.cstr()
        _eq_opts = self.u8()
        out = self.read_object_list()
        return self._cleanup(out), self.uncertain

    def _cleanup(self, s: str) -> str:
        s = re.sub(r"\s+", " ", s).strip()
        s = re.sub(r"\s+([,.)\]])", r"\1", s)
        s = re.sub(r"([(\[])\s+", r"\1", s)
        return s

    def read_object_list(self) -> str:
        parts = []
        while self.pos < self.n:
            rec = self.u8()
            if rec == 0:  # END
                break
            elif rec == 1:  # LINE
                opts = self.u8()
                if opts & 0x08:
                    self.skip_nudge()
                if opts & 0x04:
                    self.u16()  # line spacing
                if opts & 0x02:
                    self.skip_inline_ruler()
                if not (opts & 0x01):  # not NULL
                    parts.append(self.read_object_list())
            elif rec == 2:  # CHAR (MTEF v5 spec bit flags)
                opts = self.u8()
                if opts & 0x08:  # xfNUDGE
                    self.skip_nudge()
                typeface = self.read_signed_int()
                mtcode = self.u16() if not (opts & 0x20) else 0  # xfENC_NO_MTCODE = 0x20
                if opts & 0x04:  # xfENC_CHAR_8
                    self.u8()
                elif opts & 0x10:  # xfENC_CHAR_16
                    self.u16()
                if opts & 0x01:  # xfEMBELL
                    emb = self.read_object_list()
                    ch = self._mtcode_to_tex(mtcode, typeface)
                    parts.append(self._apply_embellish(ch, emb))
                else:
                    parts.append(self._mtcode_to_tex(mtcode, typeface))
            elif rec == 3:  # TMPL
                opts = self.u8()
                if opts & 0x08:
                    self.skip_nudge()
                selector = self.u8()
                var = self.u8()
                if var & 0x80:
                    var2 = self.u8()
                    var = (var & 0x7F) | (var2 << 7)
                _tmpl_opts = self.u8()
                slots = self.read_slot_list()
                parts.append(self._format_template(selector, var, slots))
            elif rec == 4:  # PILE
                opts = self.u8()
                if opts & 0x08:
                    self.skip_nudge()
                _halign = self.u8()
                _valign = self.u8()
                if opts & 0x02:
                    self.skip_inline_ruler()
                lines = self.read_slot_list()
                parts.append(r" \\ ".join(x for x in lines if x))
            elif rec == 5:  # MATRIX
                opts = self.u8()
                if opts & 0x08:
                    self.skip_nudge()
                _valign = self.u8()
                _hjust = self.u8()
                _vjust = self.u8()
                rows = self.u8()
                cols = self.u8()
                # partition lines: ceil((rows+1)/4) + ceil((cols+1)/4) bytes
                r_bytes = (rows + 1 + 3) // 4
                c_bytes = (cols + 1 + 3) // 4
                self.pos += r_bytes + c_bytes
                cells = self.read_slot_list()
                row_strs = []
                for r in range(rows):
                    row_cells = cells[r * cols : (r + 1) * cols]
                    row_strs.append(" & ".join(row_cells))
                parts.append(r"\begin{array}{" + "c" * cols + "}" + r" \\ ".join(row_strs) + r"\end{array}")
            elif rec == 6:  # EMBELL
                opts = self.u8()
                if opts & 0x08:
                    self.skip_nudge()
                emb = self.u8()
                parts.append(f"__EMB_{emb}__")
            elif rec == 7:  # RULER
                n_stops = self.u8()
                for _ in range(n_stops):
                    self.u8()
                    self.u16()
            elif rec == 8:  # FONT_STYLE_DEF
                self.read_unsigned_int()
                self.u8()
            elif rec == 9:  # SIZE
                lsize = self.u8()
                if lsize == 100:
                    self.u8()
                    self.i16()
                elif lsize == 101:
                    self.i16()
                else:
                    self.u8()
            elif rec in (10, 11, 12, 13, 14):  # FULL, SUB, SUB2, SYM, SUBSYM
                pass
            elif rec == 15:  # COLOR
                self.read_unsigned_int()
            elif rec == 16:  # COLOR_DEF
                opts = self.u8()
                n_vals = 4 if (opts & 0x01) else 3
                for _ in range(n_vals):
                    self.u16()
                if opts & 0x04:
                    self.cstr()
            elif rec == 17:  # FONT_DEF
                self.read_unsigned_int()
                self.cstr()
            elif rec == 18:  # EQN_PREFS
                _opts = self.u8()
                # sizes
                n_sz = self.u8()
                self._skip_nibbles(n_sz)
                # spaces
                n_sp = self.u8()
                self._skip_nibbles(n_sp)
                # styles
                n_st = self.u8()
                for _ in range(n_st):
                    c = self.u8()
                    if c != 0:
                        self.u8()
            elif rec == 19:  # ENCODING_DEF
                self.cstr()
            elif rec == 102:  # MathType length-prefixed TeX metadata before equation
                size = self.read_unsigned_int()
                if size > self.n - self.pos:
                    self.uncertain = True
                    break
                self.pos += size
            elif rec >= 100:  # future record
                break
            else:
                self.uncertain = True
                break
        return "".join(parts)

    def _skip_nibbles(self, count: int):
        # MTEF nibble-encoded dimension array: terminates each value with 0xF nibble
        found = 0
        while found < count and self.pos < self.n:
            b = self.u8()
            hi = (b >> 4) & 0xF
            lo = b & 0xF
            if hi == 0xF:
                found += 1
            if found < count and lo == 0xF:
                found += 1

    def read_slot_list(self) -> list[str]:
        slots = []
        while self.pos < self.n:
            rec = self.u8()
            if rec == 0:
                break
            elif rec == 1:  # LINE
                opts = self.u8()
                if opts & 0x08:
                    self.skip_nudge()
                if opts & 0x04:
                    self.u16()
                if opts & 0x02:
                    self.skip_inline_ruler()
                if opts & 0x01:
                    slots.append("")
                else:
                    slots.append(self.read_object_list())
            elif rec == 4:  # PILE as slot
                opts = self.u8()
                if opts & 0x08:
                    self.skip_nudge()
                self.u8()
                self.u8()
                if opts & 0x02:
                    self.skip_inline_ruler()
                lines = self.read_slot_list()
                slots.append(r" \\ ".join(x for x in lines if x))
            elif rec == 2:  # CHAR (fence char inside TMPL!)
                opts = self.u8()
                if opts & 0x08:
                    self.skip_nudge()
                typeface = self.read_signed_int()
                mtcode = self.u16() if not (opts & 0x20) else 0
                if opts & 0x04:
                    self.u8()
                elif opts & 0x10:
                    self.u16()
                if opts & 0x01:
                    self.read_object_list()
                # Fence chars are handled by template selector, ignore or store
                slots.append("__FENCE:" + self._mtcode_to_tex(mtcode, typeface))
            elif rec == 15:  # COLOR between slots: transparent, keep reading slots
                self.read_unsigned_int()
            else:
                # Rewind 1 byte and parse remaining as generic object
                self.pos -= 1
                slots.append(self.read_object_list())
                break
        return slots

    def skip_inline_ruler(self):
        # LINE and PILE encode a count followed by (type, offset) triples.
        stops = self.u8()
        for _ in range(stops):
            self.u8()
            self.u16()

    def _mtcode_to_tex(self, code: int, typeface: int) -> str:
        if code == 9:
            return " "
        if code == 0:
            return ""
        if code in MTCODE_MAP:
            return MTCODE_MAP[code]
        if 0x20 <= code <= 0x7E:
            ch = chr(code)
            if ch == "%":
                return r"\%"
            if ch == "$":
                return r"\$"
            return ch
        if 0x00A0 <= code <= 0x9FFF or 0xFF00 <= code <= 0xFFEF:
            return chr(code)
        self.uncertain = True
        return ""

    def _apply_embellish(self, ch: str, emb: str) -> str:
        if "__EMB_17__" in emb:  # bar
            return rf"\overline{{{ch}}}"
        if "__EMB_2__" in emb:  # prime
            return ch + "'"
        if "__EMB_3__" in emb:  # double prime
            return ch + "''"
        if "__EMB_11__" in emb:  # dot
            return rf"\dot{{{ch}}}"
        if "__EMB_16__" in emb:  # hat
            return rf"\hat{{{ch}}}"
        return ch

    def _format_template(self, sel: int, var: int, raw_slots: list[str]) -> str:
        slots = [s for s in raw_slots if not s.startswith("__FENCE:")]
        s0 = slots[0] if len(slots) > 0 else ""
        s1 = slots[1] if len(slots) > 1 else ""
        s2 = slots[2] if len(slots) > 2 else ""

        # Common MTEF v5 template selectors
        if sel == 23 and s1 in ("⌢", "︵"):
            return rf"\overset{{\frown}}{{{s0}}}"
        if sel == 0:  # ANGLE (or generic container whose CHAR slots are content)
            _fences = [s[len("__FENCE:"):] for s in raw_slots if s.startswith("__FENCE:")]
            if _fences and all(re.fullmatch(r"[A-Za-z0-9=Cc.+*/-]", f or " ") for f in _fences):
                # CHAR records at slot level are literal content (e.g. leading
                # digits `216` of `216^{-2/3}=...`), not fence glyphs.
                _content = "".join(x for x in raw_slots if not x.startswith("__FENCE:"))
                return "".join(_fences) + _content
            return rf"\langle {s0} \rangle"
        if sel == 1:  # PAREN
            return rf"({s0})"
        if sel == 2:  # BRACE
            if r"\\" in s0:
                return rf"\begin{{cases}} {s0} \end{{cases}}"
            return rf"\{{{s0}\}}"
        if sel == 3:  # BRACK
            return rf"[{s0}]"
        if sel == 4:  # BAR (abs)
            return rf"|{s0}|"
        if sel == 5:  # DBAR
            return rf"\|{s0}\|"
        if sel == 6:  # FLOOR
            return rf"\lfloor {s0} \rfloor"
        if sel == 7:  # CEILING
            return rf"\lceil {s0} \rceil"
        if sel == 10:  # ROOT
            if s1:
                return rf"\sqrt[{s1}]{{{s0}}}"
            return rf"\sqrt{{{s0}}}"
        if sel == 11:  # FRACT
            return rf"\frac{{{s0}}}{{{s1}}}"
        if sel == 12:  # UBAR
            return rf"\underline{{{s0}}}"
        if sel == 13:  # OBAR
            return rf"\overline{{{s0}}}"
        if sel == 14:  # ARROW
            return rf"\overrightarrow{{{s0}}}"
        if sel == 27:  # SUB
            return rf"_{{{s0}}}"
        if sel == 28:  # SUP
            return rf"^{{{s0}}}"
        if sel == 29:  # SUBSUP
            out = ""
            if s0:
                out += rf"_{{{s0}}}"
            if s1:
                out += rf"^{{{s1}}}"
            return out
        if sel == 35:  # SLFRACT
            return rf"\frac{{{s0}}}{{{s1}}}"
        if sel == 37:  # LDIV (long division)
            self.uncertain = True
            return rf"{s1} \div {s0}" if s1 else s0
        if sel in (15, 16, 17, 18, 19, 20, 21, 22):  # big ops (int, sum, prod)
            op_map = {15: r"\int", 16: r"\sum", 17: r"\prod", 18: r"\coprod", 19: r"\bigcup", 20: r"\bigcap"}
            op = op_map.get(sel, "")
            sub = f"_{{{s1}}}" if s1 else ""
            sup = f"^{{{s2}}}" if s2 else ""
            return f"{op}{sub}{sup} {s0}"
        if sel in (30, 31, 32, 33, 34):  # limits / braces / horizontal brackets
            return s0
        # Fallback: join non-empty slots
        self.uncertain = True
        return " ".join(x for x in slots if x)


class MTEF3Parser:
    """Minimal resilient MTEF v3 (Equation Editor 3.0) binary parser -> LaTeX."""

    def __init__(self, buf: bytes):
        self.buf = buf
        self.pos = 0
        self.n = len(buf)
        self.uncertain = False

    def u8(self) -> int:
        if self.pos >= self.n:
            raise EOFError()
        v = self.buf[self.pos]
        self.pos += 1
        return v

    def u16(self) -> int:
        if self.pos + 2 > self.n:
            raise EOFError()
        v = struct.unpack_from("<H", self.buf, self.pos)[0]
        self.pos += 2
        return v

    def i16(self) -> int:
        if self.pos + 2 > self.n:
            raise EOFError()
        v = struct.unpack_from("<h", self.buf, self.pos)[0]
        self.pos += 2
        return v

    def skip_nudge(self):
        dx = self.u8()
        dy = self.u8()
        if dx == 128 and dy == 128:
            self.i16()
            self.i16()

    def parse(self) -> tuple[str, bool]:
        if self.n < 6 or self.u8() != 3:
            return "", True
        self.pos += 4  # platform, product, ver, subver
        out = self.read_list()
        out = re.sub(r"\s+", " ", out).strip()
        return out, self.uncertain

    def read_list(self) -> str:
        parts = []
        while self.pos < self.n:
            tag = self.u8()
            rec = tag & 0x0F
            opts = (tag >> 4) & 0x0F
            if rec == 0:  # END
                break
            elif rec == 1:  # LINE
                if opts & 0x08:
                    self.skip_nudge()
                if opts & 0x04:
                    self.u16()
                if opts & 0x02:
                    self.read_list()
                if not (opts & 0x01):
                    parts.append(self.read_list())
            elif rec == 2:  # CHAR (MTEF 3: opts bit 0 is italic/flag, bit 1 is xfEMBELL, bit 3 is xfNUDGE)
                if opts & 0x08:
                    self.skip_nudge()
                _typeface = self.u8()
                code = self.u16()
                if opts & 0x02:
                    self.read_list()
                parts.append(self._code_to_tex(code))
            elif rec == 3:  # TMPL
                if opts & 0x08:
                    self.skip_nudge()
                sel = self.u8()
                var = self.u8()
                if var & 0x80:
                    self.u8()
                _topts = self.u8()
                slots = self.read_slots()
                parts.append(self._fmt_tmpl(sel, slots))
            elif rec == 4:  # PILE
                if opts & 0x08:
                    self.skip_nudge()
                self.u8()
                self.u8()
                if opts & 0x02:
                    self.read_list()
                parts.append(r" \\ ".join(self.read_slots()))
            elif rec == 6:  # EMBELL
                if opts & 0x08:
                    self.skip_nudge()
                self.u8()
            elif rec == 7:  # RULER
                n = self.u8()
                self.pos += n * 3
            elif rec == 8:  # FONT
                self.u8()
                self.u8()
                while self.pos < self.n and self.buf[self.pos] != 0:
                    self.pos += 1
                self.pos += 1
            elif rec == 9:  # SIZE
                ls = self.u8()
                if ls == 100:
                    self.pos += 3
                elif ls == 101:
                    self.pos += 2
                else:
                    self.pos += 1
            elif rec in (10, 11, 12, 13, 14):  # FULL..SUBSYM
                pass
            else:
                self.uncertain = True
                break
        return "".join(parts)

    def read_slots(self) -> list[str]:
        slots = []
        while self.pos < self.n:
            tag = self.u8()
            rec = tag & 0x0F
            opts = (tag >> 4) & 0x0F
            if rec == 0:
                break
            elif rec == 1:
                if opts & 0x08:
                    self.skip_nudge()
                if opts & 0x04:
                    self.u16()
                if opts & 0x02:
                    self.read_list()
                slots.append("" if (opts & 0x01) else self.read_list())
            elif rec == 2:
                if opts & 0x08:
                    self.skip_nudge()
                self.u8()
                self.u16()
                if opts & 0x02:
                    self.read_list()
            elif rec in (9, 10, 11, 12, 13, 14):  # SIZE / FULL..SUBSYM between slots
                if rec == 9:
                    ls = self.u8()
                    self.pos += 3 if ls == 100 else (2 if ls == 101 else 1)
            else:
                self.pos -= 1
                slots.append(self.read_list())
                break
        return slots

    def _code_to_tex(self, code: int) -> str:
        if code in MTCODE_MAP:
            return MTCODE_MAP[code]
        if 0x20 <= code <= 0x7E:
            ch = chr(code)
            return r"\%" if ch == "%" else (r"\$" if ch == "$" else ch)
        if 0x00A0 <= code <= 0x9FFF or 0xFF00 <= code <= 0xFFEF:
            return chr(code)
        self.uncertain = True
        return ""

    def _fmt_tmpl(self, sel: int, slots: list[str]) -> str:
        s0 = slots[0] if len(slots) > 0 else ""
        s1 = slots[1] if len(slots) > 1 else ""
        if sel == 39 and s1 in ("⌢", "︵"):
            return rf"\overset{{\frown}}{{{s0}}}"
        if sel == 1:
            return f"({s0})"
        if sel == 3:
            return f"[{s0}]"
        if sel == 4:
            return f"|{s0}|"
        if sel == 13:  # ROOT (MTEF 3)
            return rf"\sqrt[{s1}]{{{s0}}}" if s1 else rf"\sqrt{{{s0}}}"
        if sel == 14:  # FRACT (MTEF 3)
            return rf"\frac{{{s0}}}{{{s1}}}"
        if sel == 15:  # SUBSUP / SUP / SUB (MTEF 3: slot0=sub, slot1=sup)
            out = ""
            if s0:
                out += f"_{{{s0}}}"
            if s1:
                out += f"^{{{s1}}}"
            return out
        if sel == 16:  # UBAR
            return rf"\underline{{{s0}}}"
        if sel == 17:  # OBAR
            return rf"\overline{{{s0}}}"
        self.uncertain = True
        return " ".join(x for x in slots if x)


def ole_bin_to_latex(ole_bytes: bytes) -> tuple[str, bool]:
    """Decode MathType / Equation Editor OLE .bin bytes -> (latex, uncertain)."""
    streams = parse_ole_streams(ole_bytes)
    eq = streams.get("Equation Native")
    if not eq or len(eq) < 34:
        return "", True
    hdr_len = struct.unpack_from("<H", eq, 0)[0]
    if hdr_len >= len(eq):
        return "", True
    mtef = eq[hdr_len:]
    try:
        ver = mtef[0]
        if ver == 5:
            return MTEF5Parser(mtef).parse()
        if ver == 3:
            return MTEF3Parser(mtef).parse()
        return "", True
    except Exception:
        return "", True


# ============================================================================
# 2. Word Native OMML (m:oMath) -> LaTeX
# ============================================================================

def _local(tag: str) -> str:
    return tag.split("}", 1)[1] if "}" in tag else tag


def omml_to_latex(node: ET.Element) -> str:
    tag = _local(node.tag)
    if tag in ("oMath", "oMathPara", "e", "num", "den", "sub", "sup", "deg", "fName", "lim"):
        return "".join(omml_to_latex(c) for c in node)
    if tag == "r":
        txt = "".join((t.text or "") for t in node.findall(".//m:t", NS))
        txt = (
            txt.replace("×", r"\times ")
            .replace("÷", r"\div ")
            .replace("−", "-")
            .replace("≤", r"\le ")
            .replace("≥", r"\ge ")
            .replace("≠", r"\neq ")
            .replace("±", r"\pm ")
            .replace("°", r"^\circ")
            .replace("∠", r"\angle ")
            .replace("△", r"\triangle ")
            .replace("π", r"\pi ")
            .replace("∴", r"\therefore ")
            .replace("∵", r"\because ")
        )
        return txt
    if tag == "f":
        num = node.find("m:num", NS)
        den = node.find("m:den", NS)
        return rf"\frac{{{omml_to_latex(num) if num is not None else ''}}}{{{omml_to_latex(den) if den is not None else ''}}}"
    if tag == "rad":
        deg = node.find("m:deg", NS)
        e = node.find("m:e", NS)
        deg_s = omml_to_latex(deg).strip() if deg is not None else ""
        e_s = omml_to_latex(e) if e is not None else ""
        return rf"\sqrt[{deg_s}]{{{e_s}}}" if deg_s else rf"\sqrt{{{e_s}}}"
    if tag == "sSup":
        e = node.find("m:e", NS)
        sup = node.find("m:sup", NS)
        return rf"{omml_to_latex(e) if e is not None else ''}^{{{omml_to_latex(sup) if sup is not None else ''}}}"
    if tag == "sSub":
        e = node.find("m:e", NS)
        sub = node.find("m:sub", NS)
        return rf"{omml_to_latex(e) if e is not None else ''}_{{{omml_to_latex(sub) if sub is not None else ''}}}"
    if tag == "sSubSup":
        e = node.find("m:e", NS)
        sub = node.find("m:sub", NS)
        sup = node.find("m:sup", NS)
        return rf"{omml_to_latex(e) if e is not None else ''}_{{{omml_to_latex(sub) if sub is not None else ''}}}^{{{omml_to_latex(sup) if sup is not None else ''}}}"
    if tag == "d":
        dPr = node.find("m:dPr", NS)
        beg, end = "(", ")"
        if dPr is not None:
            bc = dPr.find("m:begChr", NS)
            ec = dPr.find("m:endChr", NS)
            if bc is not None:
                beg = bc.attrib.get(f"{{{NS['m']}}}val", "(")
            if ec is not None:
                end = ec.attrib.get(f"{{{NS['m']}}}val", ")")
        inner = ",".join(omml_to_latex(e) for e in node.findall("m:e", NS))
        return f"{beg}{inner}{end}"
    if tag == "bar":
        e = node.find("m:e", NS)
        return rf"\overline{{{omml_to_latex(e) if e is not None else ''}}}"
    if tag == "m":
        rows = []
        for mr in node.findall("m:mr", NS):
            rows.append(" & ".join(omml_to_latex(e) for e in mr.findall("m:e", NS)))
        return r"\begin{matrix}" + r" \\ ".join(rows) + r"\end{matrix}"
    if tag == "func":
        fn = node.find("m:fName", NS)
        e = node.find("m:e", NS)
        return f"{omml_to_latex(fn) if fn is not None else ''} {omml_to_latex(e) if e is not None else ''}"
    return "".join(omml_to_latex(c) for c in node)


# ============================================================================
# 3. Symbol Font Map & Full DOCX Extractor
# ============================================================================

SYMBOL_FONT_MAP = {
    "\uf02b": "+",
    "\uf02d": "-",
    "\uf03c": "<",
    "\uf03d": "=",
    "\uf03e": ">",
    "\uf0b4": "×",
    "\uf0b8": "÷",
    "\uf0b0": "°",
    "\uf0b1": "±",
    "\uf0b9": "≠",
    "\uf0a3": "≤",
    "\uf0b3": "≥",
    "\uf0d0": "∠",
    "\uf044": "△",
    "\uf05c": "∴",
    "\uf070": "π",
    "\uf061": "α",
    "\uf062": "β",
    "\uf071": "θ",
    "\uf0bb": "≈",
    "\uf05e": "⊥",
    "\uf020": " ",
}

SYMBOL_ASCII_MAP = {
    "+": "+",
    "-": "-",
    "=": "=",
    "´": "×",
    "¸": "÷",
    "°": "°",
    "±": "±",
    "¹": "≠",
    "£": "≤",
    "³": "≥",
    "Ð": "∠",
    "D": "△",
    "\\": "∴",
    "p": "π",
    "q": "θ",
    "a": "α",
    "b": "β",
    "»": "≈",
    "^": "⊥",
}


def extract_docx(docx_path: str, media_out_dir: str = None, vector_images: dict = None) -> dict:
    """
    Extract ordered blocks (paragraphs & tables) with inline LaTeX formulas,
    native image filenames, and DrawingML/VML figure markers.
    """
    _ab = os.path.abspath(docx_path)
    _src_rel = os.path.relpath(_ab, ROOT).replace("\\", "/")
    if len(_ab) > 240 and not _ab.startswith("\\\\?\\"):
        docx_path = "\\\\?\\" + _ab
    with zipfile.ZipFile(docx_path) as z:
        # Load relationships
        rels = {}
        if "word/_rels/document.xml.rels" in z.namelist():
            r_root = ET.fromstring(z.read("word/_rels/document.xml.rels"))
            for rel in r_root:
                rid = rel.attrib.get("Id")
                target = rel.attrib.get("Target", "")
                rtype = rel.attrib.get("Type", "")
                if rid:
                    rels[rid] = (target, rtype)

        doc_root = ET.fromstring(z.read("word/document.xml"))
        standalone_vector_targets = set()
        for node in doc_root.findall('.//w:drawing', NS) + doc_root.findall('.//w:r/w:pict', NS):
            for media in node.findall('.//a:blip', NS) + node.findall('.//v:imagedata', NS):
                rid = media.attrib.get(f"{{{NS['r']}}}embed", media.attrib.get(f"{{{NS['r']}}}id", ''))
                standalone_vector_targets.add(rels.get(rid, ('', ''))[0])
        # Preserve original standalone media. Equation previews are handled only
        # when their equation decoder fails, rather than copying every formula.
        extracted_media = {}
        if media_out_dir:
            os.makedirs(media_out_dir, exist_ok=True)
            prefix = os.path.splitext(os.path.basename(docx_path))[0]
            for name in z.namelist():
                if name.startswith("word/media/"):
                    ext = os.path.splitext(name)[1].lower()
                    if ext in ('.wmf', '.emf') and name.replace('word/', '') not in standalone_vector_targets:
                        continue
                    if ext in (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tif", ".tiff", ".webp", ".wmf", ".emf"):
                        convert = ext not in (".png", ".jpg", ".jpeg", ".gif")
                        out_name = f"{prefix}__{os.path.basename(name)}" + ('.png' if convert else '')
                        out_p = os.path.join(media_out_dir, out_name)
                        if convert:
                            try:
                                render_original_media(z.read(name)).save(out_p)
                            except Exception:
                                # A corrupt/degenerate WMF/EMF preview must not abort
                                # the whole manifest extraction; skip this media file.
                                continue
                        else:
                            with open(out_p, "wb") as mf:
                                mf.write(z.read(name))
                        extracted_media[name.replace("word/", "")] = out_name

        ole_cache = {}
        media_extents = {}
        stats = {"omml": 0, "ole_ok": 0, "ole_uncertain": 0, "drawings": 0, "bitmaps": 0}

        def decode_ole(rid: str) -> str:
            if rid in ole_cache:
                return ole_cache[rid]
            target, _ = rels.get(rid, ("", ""))
            zpath = "word/" + target.lstrip("/")
            if zpath not in z.namelist():
                ole_cache[rid] = "[[OLE_MISSING]]"
                return ole_cache[rid]
            tex, uncertain = ole_bin_to_latex(z.read(zpath))
            if not tex:
                stats["ole_uncertain"] += 1
                res = f"[[EQ_CHECK:{os.path.basename(zpath)}]]"
            elif uncertain:
                stats["ole_uncertain"] += 1
                res = f"${tex}$[[CHECK]]"
            else:
                stats["ole_ok"] += 1
                res = f"${tex}$"
            ole_cache[rid] = res
            return res

        def run_to_text(r_el: ET.Element) -> str:
            rPr = r_el.find("w:rPr", NS)
            font_name = ""
            vert_align = ""
            if rPr is not None:
                rf = rPr.find("w:rFonts", NS)
                if rf is not None:
                    font_name = (
                        rf.attrib.get(f"{{{NS['w']}}}ascii", "")
                        or rf.attrib.get(f"{{{NS['w']}}}hAnsi", "")
                        or ""
                    ).lower()
                va = rPr.find("w:vertAlign", NS)
                if va is not None:
                    vert_align = va.attrib.get(f"{{{NS['w']}}}val", "")

            out = []
            for child in r_el:
                ltag = _local(child.tag)
                if ltag == "t":
                    t = child.text or ""
                    if "symbol" in font_name:
                        t = "".join(SYMBOL_FONT_MAP.get(c, SYMBOL_ASCII_MAP.get(c, c)) for c in t)
                    else:
                        t = "".join(SYMBOL_FONT_MAP.get(c, c) for c in t)
                    if vert_align == "superscript" and t.strip():
                        t = f"$^{{{t.strip()}}}$"
                    elif vert_align == "subscript" and t.strip():
                        t = f"$_{{{t.strip()}}}$"
                    out.append(t)
                elif ltag == "sym":
                    fnt = child.attrib.get(f"{{{NS['w']}}}font", "").lower()
                    ch_hex = child.attrib.get(f"{{{NS['w']}}}char", "")
                    if ch_hex:
                        cp = int(ch_hex, 16)
                        c = chr(cp)
                        if "symbol" in fnt:
                            out.append(SYMBOL_FONT_MAP.get(c, SYMBOL_ASCII_MAP.get(chr(cp & 0xFF), c)))
                        else:
                            out.append(SYMBOL_FONT_MAP.get(c, c))
                elif ltag == "tab":
                    out.append("\t")
                elif ltag == "br":
                    out.append("\n")
                elif ltag == "object":
                    ole = child.find(".//o:OLEObject", NS)
                    if ole is not None:
                        rid = ole.attrib.get(f"{{{NS['r']}}}id", "")
                        progid = ole.attrib.get('ProgID', '').lower()
                        decoded = decode_ole(rid) if any(k in progid for k in ('equation', 'dsmt', 'mathtype')) else ''
                        # Word.Picture OLE objects are diagrams, not MathType formulas.
                        # Preserve the actual embedded vector preview instead of dropping it.
                        if (not decoded or '[[EQ_CHECK:' in decoded or '[[OLE_MISSING]]' in decoded) and media_out_dir:
                            preview = child.find('.//v:imagedata', NS)
                            preview_rid = preview.attrib.get(f"{{{NS['r']}}}id", '') if preview is not None else ''
                            target, _ = rels.get(preview_rid, ('', ''))
                            preview_path = 'word/' + target.lstrip('/')
                            if target and preview_path in z.namelist():
                                try:
                                    from PIL import Image
                                    import io
                                    fname = os.path.splitext(os.path.basename(docx_path))[0] + '__olepreview_' + rid + '.png'
                                    render_original_media(z.read(preview_path)).save(os.path.join(media_out_dir, fname))
                                    shape = child.find('.//v:shape', NS)
                                    style = shape.attrib.get('style', '') if shape is not None else ''
                                    w = re.search(r'width\s*:\s*([\d.]+)pt', style)
                                    h = re.search(r'height\s*:\s*([\d.]+)pt', style)
                                    if w and h:media_extents[fname] = [round(float(w[1])*4/3), round(float(h[1])*4/3)]
                                    out.append(f'[[IMG:{fname}]]')
                                    stats['bitmaps'] += 1
                                    continue
                                except (OSError, ValueError):
                                    pass
                        out.append(decoded or decode_ole(rid))
                elif ltag == "AlternateContent":
                    # Handle mc:AlternateContent nested inside w:r (only take mc:Choice!)
                    choice = child.find("mc:Choice", NS)
                    if choice is not None:
                        fake_r = ET.Element(f"{{{NS['w']}}}r")
                        for sub in choice:
                            fake_r.append(sub)
                        out.append(run_to_text(fake_r))
                elif ltag == "drawing":
                    native_vector = None
                    doc_pr = child.find('.//wp:docPr', NS)
                    if doc_pr is not None and vector_images:
                        native_name = doc_pr.attrib.get('name', '')
                        native_vector = vector_images.get(native_name+'::'+doc_pr.attrib.get('id','')) or vector_images.get(native_name)
                    if native_vector:
                        fname = native_vector['file']
                        media_extents[fname] = native_vector['extent']
                        out.append(f'[[IMG:{fname}]]')
                        stats['bitmaps'] += 1
                        continue
                    # Check if simple embedded bitmap or vector drawing
                    blips = child.findall(".//a:blip", NS)
                    txbx = child.findall(".//w:txbxContent", NS)
                    ext_el = child.find(".//wp:extent", NS)
                    ext_px = None
                    if ext_el is not None:
                        cx = int(ext_el.attrib.get("cx", "0") or 0)
                        cy = int(ext_el.attrib.get("cy", "0") or 0)
                        if cx > 0 and cy > 0:
                            ext_px = [round(cx / 9525.0), round(cy / 9525.0)]
                    if blips and not txbx:
                        for b in blips:
                            rid = b.attrib.get(f"{{{NS['r']}}}embed", "")
                            target, _ = rels.get(rid, ("", ""))
                            if target and target in extracted_media:
                                stats["bitmaps"] += 1
                                fname = extracted_media.get(target, os.path.basename(target))
                                if ext_px and fname not in media_extents:
                                    media_extents[fname] = ext_px
                                out.append(f"[[IMG:{fname}]]")
                    else:
                        stats["drawings"] += 1
                        # Also capture any text inside drawing textboxes for reference
                        tb_txts = []
                        for tb in txbx:
                            for tp in tb.findall(".//w:p", NS):
                                s = para_to_text(tp).strip()
                                if s:
                                    tb_txts.append(s)
                        hint = (" " + " | ".join(tb_txts[:6])) if tb_txts else ""
                        out.append(f"[[DRAWING{hint}]]")
                elif ltag == "pict":
                    # VML legacy fallback (often paired inside mc:AlternateContent)
                    im = child.find(".//v:imagedata", NS)
                    if im is not None:
                        rid = im.attrib.get(f"{{{NS['r']}}}id", "")
                        target, _ = rels.get(rid, ("", ""))
                        if target and target in extracted_media:
                            stats["bitmaps"] += 1
                            fname = extracted_media.get(target, os.path.basename(target))
                            shape = child.find(".//v:shape", NS)
                            if shape is not None and fname not in media_extents:
                                st = shape.attrib.get("style", "")
                                mw = re.search(r"width\s*:\s*([\d.]+)\s*(pt|in|cm|px)", st, re.I)
                                mh = re.search(r"height\s*:\s*([\d.]+)\s*(pt|in|cm|px)", st, re.I)
                                if mw and mh:
                                    def _to_px(val, unit):
                                        v = float(val)
                                        u = unit.lower()
                                        if u == "pt": return round(v * 96.0 / 72.0)
                                        if u == "in": return round(v * 96.0)
                                        if u == "cm": return round(v * 96.0 / 2.54)
                                        return round(v)
                                    media_extents[fname] = [_to_px(mw.group(1), mw.group(2)), _to_px(mh.group(1), mh.group(2))]
                            out.append(f"[[IMG:{fname}]]")
            return "".join(out)

        def para_to_text(p_el: ET.Element) -> str:
            parts = []
            for child in p_el:
                ltag = _local(child.tag)
                if ltag == "r":
                    parts.append(run_to_text(child))
                elif ltag == "oMath":
                    stats["omml"] += 1
                    tex = omml_to_latex(child).strip()
                    if tex:
                        parts.append(f"${tex}$")
                elif ltag == "oMathPara":
                    for om in child.findall("m:oMath", NS):
                        stats["omml"] += 1
                        tex = omml_to_latex(om).strip()
                        if tex:
                            parts.append(f"$${tex}$$")
                elif ltag == "AlternateContent":
                    # Only take mc:Choice (ignore mc:Fallback to prevent duplicate text/drawings!)
                    choice = child.find("mc:Choice", NS)
                    if choice is not None:
                        for sub in choice:
                            if _local(sub.tag) == "r":
                                parts.append(run_to_text(sub))
                            elif _local(sub.tag) == "drawing":
                                fake_r = ET.Element(f"{{{NS['w']}}}r")
                                fake_r.append(sub)
                                parts.append(run_to_text(fake_r))
                elif ltag in ("hyperlink", "ins", "smartTag", "sdt", "sdtContent", "customXml", "fldSimple"):
                    # Legacy smart tags frequently wrap coefficients/variables. Walk
                    # their content in order, retaining run fonts and superscripts.
                    # Deleted revisions and AlternateContent fallbacks stay excluded.
                    parts.append(para_to_text(child))
            s = "".join(parts)
            # Merge adjacent superscript/subscript runs like `$^{15}$$^{-2}$` -> `$^{15-2}$` before merging `$ $`
            while re.search(r"\^\{([^{}]+)\}\$\s*\$\^\{([^{}]+)\}", s):
                s = re.sub(r"\^\{([^{}]+)\}\$\s*\$\^\{([^{}]+)\}", lambda m: f"^{{{m.group(1)}{m.group(2).replace('–', '-').replace('−', '-')}}}", s)
            # Merge adjacent $a$$b$ produced by consecutive OLE/OMML/superscripts cleanly
            s = re.sub(r"\$\s*\$", " ", s)
            return s

        body = doc_root.find("w:body", NS)
        blocks = []
        for child in body:
            ltag = _local(child.tag)
            if ltag == "p":
                txt = para_to_text(child).strip()
                if txt:
                    blocks.append({"type": "p", "text": txt})
            elif ltag == "tbl":
                rows = []
                for tr in child.findall("w:tr", NS):
                    cells = []
                    for tc in tr.findall("w:tc", NS):
                        paragraphs = [para_to_text(p).strip() for p in tc.findall("w:p", NS)]
                        ct = "\n".join(t for t in paragraphs if t)
                        cells.append(ct)
                    if any(cells):
                        rows.append(cells)
                if rows:
                    blocks.append({"type": "tbl", "rows": rows})

        return {
            "source_docx": _src_rel,
            "stats": stats,
            "extracted_media": extracted_media,
            "media_extents": media_extents,
            "blocks": blocks,
        }


def extract_from_manifest(manifest_path: str):
    with open(manifest_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    book_id = cfg["book_id"]
    base_dir = cfg.get("base_dir", "")
    if base_dir and not os.path.isabs(base_dir):
        base_dir = os.path.join(ROOT, base_dir)

    ws_dir = os.path.join(ROOT, "workspaces", book_id)
    draft_dir = os.path.join(ws_dir, "docx_draft")
    media_dir = os.path.join(draft_dir, "raw_media")
    os.makedirs(draft_dir, exist_ok=True)
    os.makedirs(media_dir, exist_ok=True)

    summary = []
    for idx, entry in enumerate(cfg["sources"], start=1):
        rel = entry["path"]
        src_abs = rel if os.path.isabs(rel) else os.path.join(base_dir or ROOT, rel)
        key = entry.get("key") or f"{idx:02d}_{os.path.splitext(os.path.basename(src_abs))[0]}"
        vector_path = os.path.join(ws_dir, 'vector_native', key, 'assets.json')
        vector_images = None
        if os.path.exists(vector_path):
            with open(vector_path, encoding='utf-8') as vf:
                vector_images = json.load(vf)
        res = extract_docx(src_abs, media_out_dir=media_dir, vector_images=vector_images)
        res["key"] = key
        res["role"] = entry.get("role", "question")
        res["chapter"] = entry.get("chapter")
        res["label"] = entry.get("label", key)

        # Write JSON draft
        j_path = os.path.join(draft_dir, f"{key}.json")
        with open(j_path, "w", encoding="utf-8") as jf:
            json.dump(res, jf, ensure_ascii=False, indent=2)

        # Write compact Markdown draft for fast visual/AI review
        md_lines = [f"# {key} — {res['label']}", f"Source: `{res['source_docx']}`", f"Stats: `{res['stats']}`", ""]
        for bi, blk in enumerate(res["blocks"]):
            if blk["type"] == "p":
                md_lines.append(f"[{bi:03d}] {blk['text']}")
            else:
                md_lines.append(f"[{bi:03d}] <TABLE {len(blk['rows'])} rows>")
                for row in blk["rows"]:
                    md_lines.append("  | " + " | ".join(c.replace("\n", " / ") for c in row) + " |")
        md_path = os.path.join(draft_dir, f"{key}.md")
        with open(md_path, "w", encoding="utf-8") as mf:
            mf.write("\n".join(md_lines) + "\n")

        st = res["stats"]
        print(
            f"[docx_extract] {key:10s} | blocks={len(res['blocks']):3d} | "
            f"ole_ok={st['ole_ok']:3d} ole_chk={st['ole_uncertain']:2d} omml={st['omml']:2d} "
            f"bitmaps={st['bitmaps']:2d} drawings={st['drawings']:2d}"
        )
        summary.append({"key": key, "blocks": len(res["blocks"]), **st})

    with open(os.path.join(draft_dir, "_summary.json"), "w", encoding="utf-8") as sf:
        json.dump(summary, sf, ensure_ascii=False, indent=2)


def main():
    parser = argparse.ArgumentParser(description="DOCX Branch Step 2: Structured XML + MathType MTEF/OMML -> LaTeX draft extractor")
    parser.add_argument("--manifest", help="Path to books/<book_id>/sources.json")
    parser.add_argument("--docx", help="Single .docx file to test-extract")
    args = parser.parse_args()
    if args.manifest:
        m_path = args.manifest if os.path.isabs(args.manifest) else os.path.join(ROOT, args.manifest)
        extract_from_manifest(m_path)
    elif args.docx:
        res = extract_docx(args.docx)
        print(json.dumps(res["stats"], ensure_ascii=False))
        for i, b in enumerate(res["blocks"][:40]):
            print(f"[{i:03d}]", b.get("text") or f"<TABLE {len(b['rows'])}>")
    else:
        parser.error("Provide --manifest or --docx")


if __name__ == "__main__":
    main()
