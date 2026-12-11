#!/usr/bin/env python3
"""Seat 036 -- author toolchain / emoji-font fingerprint (CI only).

Two questions, both falsifiable, neither assuming its answer:

1. PNG container fingerprint: chunk inventory/order/sizes, CRC status,
   IHDR fields, ancillary payloads, IDAT chunking, zlib header,
   per-row filter distribution, trailing bytes, plus pixel-level
   toolchain traces (exact-grey fraction, alpha values, saturation).
   Candidate encoders are scored by a transparent heuristic table.
   Every encoder/font attribution is a HYPOTHESIS; only a text chunk
   naming software would be direct evidence, and the script says so.

2. Per-glyph grey lookup: seats 016/029 killed whole-glyph mean grey
   and histogram shape as tone proxies. The author's hinted
   "precise normalization" (seat 010) is different: identify the
   glyph, then look up which tone's known rendered grey matches.
   No font can be downloaded in CI, so this seat tests ANALYTIC
   lookup models: candidate colour-emoji fonts (Noto, Apple, Segoe,
   Twemoji, JoyPixels, OpenMoji -- all hypotheses) parameterised by
   palette offset, outline fraction, shading spread and skin-area
   scale, crossed with four greyscale conversions (Rec.709, PIL-style
   Rec.601 luma, channel average, desaturate). Skin greys are derived
   analytically from an assumed Fitzpatrick palette (labelled
   hypothesis) and a per-glyph-class skin-area fraction derived from
   codepoints/name (hand/body/face/person/profession/pair/nonperson).
   A 3-component mixture (outline / other / skin) predicts each
   cell's mean grey, p25 grey and dark-pixel fraction.

   Test: is observed per-cell grey rank predictable from
   (glyph class, tone) under any lookup model, beyond class-only and
   tone-only cross-fit controls, a reversed-tone control, a
   class-shuffle control, and a seeded tone-permutation null that
   redoes best-of-24 model selection inside every permutation?

   Pre-registered gate: best model Spearman(pred, obs mean grey) on
   skin-bearing filled cells must be >= 0.30, beat the class-only
   control by >= 0.08, beat its reversed-tone self by >= 0.05, and
   have permutation p < 0.01. Only if the gate passes are tones
   re-derived by model inversion and tone-corrected streams checked
   as k (r-match, z-free) and d (target pubkey). If it fails, the
   result is a clean negative and zero candidates are generated.

Geometry/PNG decode reuse seat 029 (which reuses seat 016) by import:
phyllo_sqrt fit, stride-2 foreground, per-cell grey histograms.
Pure stdlib, deterministic, seeded. A hitting scalar is never
printed: HIT plus count only.
"""

import csv
import hashlib
import importlib.util
import json
import math
import random
import struct
import sys
import time
import zlib
from collections import Counter
from pathlib import Path

T0 = time.time()
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import oracle  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "seat029", str(ROOT / "experiments" / "029-tone-histograms" / "run.py"))
s29 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s29)
s16 = s29.s16

SEED = 36
PERM_TONE_REPS = 200       # best-of-24 selection redone per rep
PERM_CLASS_REPS = 200
GATE_MIN_RHO = 0.30
GATE_MIN_DELTA_CLASS = 0.08
GATE_MIN_DELTA_REVERSED = 0.05
GATE_MAX_P = 0.01

# --- Analytic lookup-model hypotheses (NOT measured font data) -------
# Assumed skin palette RGB per tone ordinal; 0 = default yellow.
# Fitzpatrick-style values, labelled hypothesis: the test is whether
# ANY such palette, under any conversion/font parameterisation,
# predicts grey rank beyond controls.
PALETTE = {
    0: (255, 204, 77),
    1: (255, 219, 172),
    2: (241, 194, 125),
    3: (224, 172, 105),
    4: (198, 134, 66),
    5: (141, 85, 36),
}
# Candidate fonts as parameter hypotheses: palette grey offset,
# dark-outline pixel fraction, shading spread (grey sd of skin area),
# skin-area scale. Raster-model notes are hypotheses about how each
# font family is typically delivered (bitmap strike / COLR / SVG).
FONTS = [
    {"name": "noto_cbdt", "offset": 0.0, "outline": 0.08,
     "spread": 28.0, "fscale": 1.00,
     "note": "hypothesis: bitmap-strike colour font, gradient shading"},
    {"name": "apple_sbix", "offset": 8.0, "outline": 0.04,
     "spread": 22.0, "fscale": 1.05,
     "note": "hypothesis: bitmap-strike, lighter palette, soft edges"},
    {"name": "segoe_colr", "offset": -6.0, "outline": 0.12,
     "spread": 14.0, "fscale": 0.98,
     "note": "hypothesis: COLR/CPAL flat layers, defined outline"},
    {"name": "twemoji_svg", "offset": 2.0, "outline": 0.16,
     "spread": 10.0, "fscale": 0.95,
     "note": "hypothesis: SVG flat fills, bold dark outline"},
    {"name": "joypixels", "offset": 12.0, "outline": 0.06,
     "spread": 18.0, "fscale": 1.02,
     "note": "hypothesis: glossy bitmap, light palette"},
    {"name": "openmoji", "offset": -2.0, "outline": 0.22,
     "spread": 8.0, "fscale": 0.90,
     "note": "hypothesis: outline-heavy flat design"},
]
CONVERSIONS = ["rec709", "rec601_pil", "average", "desaturate"]
# Per-class skin-area fraction and non-skin ("other") mean grey priors.
SKIN_FRAC = {"hand": 0.80, "body_part": 0.70, "face": 0.55,
             "person": 0.30, "profession": 0.22, "pair": 0.30,
             "nonperson": 0.05}
OTHER_GREY = {"hand": 90.0, "body_part": 100.0, "face": 120.0,
              "person": 110.0, "profession": 105.0, "pair": 110.0,
              "nonperson": 130.0}
OUTLINE_GREY = 35.0


def elapsed():
    return time.time() - T0


# ------------------------------------------------------- PNG fingerprint

def png_fingerprint(path):
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    sha = hashlib.sha256(data).hexdigest()
    meta = json.loads((ROOT / "data" / "puzzle.json").read_text())
    assert sha == meta["image"]["sha256"], "asset sha != puzzle.json"
    print("PNGF bytes=%d sha256=%s (matches puzzle.json)" % (len(data), sha))
    chunks = []
    idat_sizes = []
    idat = bytearray()
    ancillary = {}
    crc_bad = 0
    pos = 8
    trailing = None
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8].decode("latin1")
        payload = data[pos + 8:pos + 8 + length]
        assert len(payload) == length, "truncated chunk payload"
        crc_stored = struct.unpack(
            ">I", data[pos + 8 + length:pos + 12 + length])[0]
        crc_ok = (zlib.crc32(data[pos + 4:pos + 8 + length])
                  & 0xFFFFFFFF) == crc_stored
        if not crc_ok:
            crc_bad += 1
        chunks.append((ctype, pos, length))
        if ctype == "IDAT":
            idat_sizes.append(length)
            idat += payload
        elif ctype not in ("IHDR", "IEND"):
            ancillary.setdefault(ctype, []).append(payload)
        pos += 12 + length
        if ctype == "IEND":
            trailing = len(data) - pos
            break
    order = [c[0] for c in chunks]
    counts = Counter(order)
    print("PNGF chunk_order_non_idat=%s"
          % [c for c in order if c != "IDAT"])
    print("PNGF chunk_counts=%s crc_bad=%d trailing_after_iend=%s"
          % (dict(sorted(counts.items())), crc_bad, trailing))
    for ctype, off, length in chunks:
        if ctype != "IDAT":
            print("PNGF chunk %s offset=%d length=%d" % (ctype, off, length))
    if idat_sizes:
        size_hist = Counter(idat_sizes)
        print("PNGF idat_count=%d idat_total=%d idat_min=%d idat_max=%d "
              "idat_first=%d idat_last=%d idat_size_hist_top=%s"
              % (len(idat_sizes), sum(idat_sizes), min(idat_sizes),
                 max(idat_sizes), idat_sizes[0], idat_sizes[-1],
                 size_hist.most_common(5)))
    ihdr_payload = None
    for ctype, off, length in chunks:
        if ctype == "IHDR":
            ihdr_payload = data[off + 8:off + 8 + length]
    width, height, bit_depth, color_type, comp, filt, interlace = \
        struct.unpack(">IIBBBBB", ihdr_payload)
    print("PNGF ihdr width=%d height=%d bit_depth=%d color_type=%d "
          "compression=%d filter_method=%d interlace=%d"
          % (width, height, bit_depth, color_type, comp, filt, interlace))
    # Ancillary payload decoding (direct toolchain evidence if present).
    for ctype in sorted(ancillary):
        for payload in ancillary[ctype]:
            detail = "len=%d" % len(payload)
            try:
                if ctype == "gAMA" and len(payload) == 4:
                    detail = "gamma=%.5f" % (
                        struct.unpack(">I", payload)[0] / 100000.0)
                elif ctype == "pHYs" and len(payload) == 9:
                    px, py, unit = struct.unpack(">IIB", payload)
                    detail = "ppux=%d ppuy=%d unit=%d" % (px, py, unit)
                elif ctype == "sRGB" and len(payload) == 1:
                    detail = "rendering_intent=%d" % payload[0]
                elif ctype == "tIME" and len(payload) == 7:
                    detail = "time=%s" % (struct.unpack(">HBBBBB", payload),)
                elif ctype in ("tEXt", "zTXt", "iTXt"):
                    keyword = payload.split(b"\x00")[0].decode(
                        "latin1", "replace")
                    detail = "keyword=%r payload_preview=%r" % (
                        keyword, payload[:96])
                elif ctype == "iCCP":
                    detail = "profile_name=%r" % (
                        payload.split(b"\x00")[0].decode("latin1", "replace"),)
                elif ctype == "PLTE":
                    detail = "palette_entries=%d" % (len(payload) // 3)
                elif ctype == "sBIT":
                    detail = "significant_bits=%s" % list(payload)
                elif ctype == "cHRM" and len(payload) == 32:
                    detail = "chromaticities=%s" % (
                        [v / 100000.0
                         for v in struct.unpack(">IIIIIIII", payload)],)
            except Exception as exc:  # diagnostic only
                detail = "decode_error=%r" % (exc,)
            print("PNGF ancillary %s %s" % (ctype, detail))
    # zlib stream header + filter distribution.
    raw = zlib.decompress(bytes(idat))
    if len(idat) >= 2:
        cmf, flg = idat[0], idat[1]
        print("PNGF zlib cmf=%02x flg=%02x window_bits=%d flevel=%d "
              "fdict=%d header_check_ok=%s inflated=%d ratio=%.4f"
              % (cmf, flg, (cmf >> 4) + 8, flg >> 6, (flg >> 5) & 1,
                 (cmf * 256 + flg) % 31 == 0, len(raw),
                 len(idat) / float(len(raw)) if raw else 0.0))
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(color_type, 0)
    filter_counts = Counter()
    if interlace == 0 and channels and bit_depth in (8, 16):
        rowbytes = width * channels * (bit_depth // 8)
        stride = rowbytes + 1
        if len(raw) == height * stride:
            for y in range(height):
                filter_counts[raw[y * stride]] += 1
            transitions = sum(
                1 for y in range(1, height)
                if raw[y * stride] != raw[(y - 1) * stride])
            print("PNGF filter_counts=%s filter_transitions=%d/%d "
                  "(0=None 1=Sub 2=Up 3=Average 4=Paeth)"
                  % (dict(sorted(filter_counts.items())), transitions,
                     max(0, height - 1)))
        else:
            print("PNGF filter_counts skipped: inflated size mismatch")
    else:
        print("PNGF filter_counts skipped: interlace=%d" % interlace)
    features = {
        "types": set(counts), "idat_count": len(idat_sizes),
        "idat_sizes": idat_sizes, "color_type": color_type,
        "bit_depth": bit_depth, "interlace": interlace,
        "filter_counts": filter_counts, "ancillary": set(ancillary),
        "trailing": trailing, "crc_bad": crc_bad,
    }
    encoder_scores(features)
    return features


def encoder_scores(feat):
    """Heuristic encoder hypotheses. Scores rank hypotheses only;
    they are not identification. Direct evidence = text chunks."""
    types = feat["types"]
    anc = feat["ancillary"]
    bare = types <= {"IHDR", "IDAT", "IEND"}
    sizes = feat["idat_sizes"]
    uniform_small = bool(sizes) and max(sizes) <= 16384 and len(sizes) > 4
    adaptive = len(feat["filter_counts"]) >= 3
    single_filter = len(feat["filter_counts"]) == 1
    rows = []

    def add(name, score, reasons):
        rows.append((score, name, reasons))

    score, why = 0, []
    if bare:
        score += 2
        why.append("bare IHDR/IDAT/IEND is Pillow-default-like")
    if "tEXt" in anc or "iTXt" in anc:
        score += 1
        why.append("text chunk present (check keyword above)")
    if adaptive:
        score += 1
        why.append("adaptive per-row filters")
    add("pillow_pil_hypothesis", score, why)

    score, why = 0, []
    if anc & {"gAMA", "sRGB", "pHYs", "cHRM", "iCCP"}:
        score += 2
        why.append("colour/resolution ancillary chunks are libpng-tool-like")
    if uniform_small:
        score += 1
        why.append("many small uniform IDAT chunks")
    if adaptive:
        score += 1
        why.append("adaptive per-row filters")
    add("libpng_tool_hypothesis_gimp_imagemagick", score, why)

    score, why = 0, []
    if bare and feat["color_type"] == 6:
        score += 2
        why.append("bare RGBA PNG is canvas-toBlob-like")
    if feat["interlace"] == 0:
        score += 1
        why.append("non-interlaced")
    add("browser_canvas_hypothesis", score, why)

    score, why = 0, []
    if bare:
        score += 1
        why.append("bare chunk set")
    if single_filter:
        score += 1
        why.append("single filter type is simple-encoder-like")
    add("rust_image_or_go_png_hypothesis", score, why)

    score, why = 0, []
    if anc & {"iCCP", "eXIf", "pHYs"}:
        score += 2
        why.append("profile/exif/resolution chunks are libvips-like")
    if uniform_small:
        score += 1
        why.append("many small uniform IDAT chunks")
    add("sharp_libvips_hypothesis", score, why)

    rows.sort(key=lambda r: (-r[0], r[1]))
    for score, name, why in rows:
        print("ENCODER hypothesis=%s heuristic_score=%d reasons=%s"
              % (name, score, "; ".join(why) if why else "none"))
    print("ENCODER verdict=hypothesis_ranking_only "
          "direct_evidence=%s"
          % ("text_chunk_present_check_keyword"
             if anc & {"tEXt", "iTXt", "zTXt"} else "none_in_container"))


def pixel_traces(rows, width, height, fg, mw):
    """Sampled foreground toolchain traces: exact grey, alpha, sat."""
    exact = near = total = 0
    sat_sum = 0
    alpha_counts = Counter()
    grey_hist = Counter()
    for idx in fg:
        x = (idx % mw) * s16.STRIDE
        y = (idx // mw) * s16.STRIDE
        row = rows[y]
        i = 4 * x
        r, g, b, a = row[i], row[i + 1], row[i + 2], row[i + 3]
        total += 1
        sat_sum += max(r, g, b) - min(r, g, b)
        alpha_counts[a] += 1
        if r == g == b:
            exact += 1
            grey_hist[r] += 1
        if max(r, g, b) - min(r, g, b) <= 2:
            near += 1
    print("PIXTRACE fg_sampled=%d exact_grey_frac=%.4f near_grey_frac=%.4f "
          "mean_saturation=%.2f distinct_alpha=%d alpha_top=%s"
          % (total, exact / total if total else 0.0,
             near / total if total else 0.0,
             sat_sum / total if total else 0.0,
             len(alpha_counts), alpha_counts.most_common(5)))
    print("PIXTRACE exact_grey_levels=%d top_grey_levels=%s"
          % (len(grey_hist), grey_hist.most_common(10)))
    print("PIXTRACE note: exact R=G=B glyph pixels with a saturated coin "
          "would indicate greyscale conversion of the glyph layer "
          "before compositing (hypothesis, decided by numbers above)")


# ------------------------------------------------------- glyph classes

PROFESSION_WORDS = (
    "judge", "health worker", "technologist", "teacher", "firefighter",
    "mechanic", "office worker", "factory worker", "farmer", "cook",
    "student", "singer", "artist", "pilot", "astronaut", "scientist",
    "police", "detective", "guard", "construction worker",
    "businessperson", "fire fighter",
)
HAND_WORDS = (
    "hand", "finger", "thumb", "fist", "palm", "pinching",
    "nail polish", "selfie", "writing", "clapping", "folded",
    "vulcan", "horns", "call me", "crossed", "raised back",
    "love-you", "victory", "ok hand", "pinched",
)
BODY_WORDS = (
    "nose", "ear", "foot", "leg", "mechanical arm", "eye", "tongue",
    "mouth", "brain", "tooth", "bone", "lungs", "anatomical",
)
PERSON_WORDS = (
    "person", "man", "woman", "girl", "boy", "baby", "old", "princess",
    "prince", "santa", "angel", "superhero", "supervillain", "mage",
    "fairy", "vampire", "zombie", "genie", "merperson", "elf", "dancer",
    "walking", "running", "swimming", "biking", "bouncing", "lifting",
    "gesturing", "raising", "pouting", "frowning", "shrugging",
    "facepalming", "getting haircut", "getting massage", "in steamy",
    "in sauna", "climbing", "golfing", "surfing", "rowing", "cartwheel",
    "wrestling", "water polo", "handball", "juggling", "lotus",
    "kneeling", "standing", "deaf", "blind", "pregnant", "breast",
    "bald", "beard", "veil", "tuxedo", "dress", "crown", "turban",
    "headscarf", "skullcap", "ninja", "spy", "singer", "dancing",
)


def classify(name, cps, tones):
    low = name.lower()
    if len(tones) >= 2 or "people" in low or "holding hands" in low \
            or "couple" in low or "kiss:" in low or "family" in low:
        return "pair"
    if any(w in low for w in PROFESSION_WORDS):
        return "profession"
    if any(w in low for w in HAND_WORDS):
        return "hand"
    if any(w in low for w in BODY_WORDS) and "person" not in low \
            and "man" not in low and "woman" not in low:
        return "body_part"
    if "face" in low or "head" in low:
        return "face"
    if any(w in low for w in PERSON_WORDS):
        return "person"
    if tones:
        return "person"
    return "nonperson"


def grey_of(rgb, conv):
    r, g, b = rgb
    if conv == "rec709":
        return (2126 * r + 7152 * g + 722 * b) / 10000.0
    if conv == "rec601_pil":
        return (299 * r + 587 * g + 114 * b) / 1000.0
    if conv == "average":
        return (r + g + b) / 3.0
    return (max(r, g, b) + min(r, g, b)) / 2.0  # desaturate


def skin_grey(tone_value, conv, offset):
    """Analytic skin grey for tone 0 (default) or 1..5 (float ok)."""
    if tone_value is None:
        return None
    if tone_value <= 0:
        base = grey_of(PALETTE[0], conv)
    else:
        lo = max(1, min(5, int(math.floor(tone_value))))
        hi = max(1, min(5, lo + 1))
        frac = tone_value - lo if hi != lo else 0.0
        base = grey_of(PALETTE[lo], conv) * (1.0 - frac) \
            + grey_of(PALETTE[hi], conv) * frac
    return max(0.0, min(255.0, base + offset))


def predict(item, font, conv, tone_value, glyph_class):
    """Mixture-model predicted mean/p25/dark128 for one cell."""
    if tone_value is None:
        frac_skin = 0.0
        skin = OTHER_GREY[glyph_class]
    else:
        frac_skin = min(0.92, item["skin_frac"] * font["fscale"])
        skin = skin_grey(tone_value, conv, font["offset"])
    outline = font["outline"]
    if frac_skin + outline > 0.97:
        outline = max(0.0, 0.97 - frac_skin)
    other_frac = 1.0 - frac_skin - outline
    other = OTHER_GREY[glyph_class]
    mean_grey = frac_skin * skin + outline * OUTLINE_GREY \
        + other_frac * other
    comps = sorted([(OUTLINE_GREY, outline), (other, other_frac),
                    (skin, frac_skin)])
    cum = 0.0
    p25 = comps[-1][0]
    for value, weight in comps:
        cum += weight
        if cum >= 0.25:
            p25 = value
            break
    spread = max(1.0, font["spread"])
    skin_dark = 1.0 / (1.0 + math.exp((skin - 128.0) / spread)) \
        if frac_skin > 0 else 0.0
    dark128 = outline + other_frac * 0.55 + frac_skin * skin_dark
    return mean_grey, p25, dark128


def obs_stats(hist):
    total = sum(hist)
    if total < 20:
        return None
    mean_grey = sum(v * hist[v] for v in range(256)) / total
    cum = 0
    p25 = p50 = 255.0
    got25 = False
    for v in range(256):
        cum += hist[v]
        if not got25 and cum >= 0.25 * total:
            p25 = float(v)
            got25 = True
        if cum >= 0.50 * total:
            p50 = float(v)
            break
    dark128 = sum(hist[:128]) / total
    return {"mean": mean_grey, "p25": p25, "p50": p50,
            "dark128": dark128, "area": total}


# ------------------------------------------------------------ candidates

CHK = {"seen": set(), "generated": 0, "unique": 0, "muls": 0,
       "hits": 0, "k_matches": 0, "family": Counter(),
       "r": None, "s": None, "z": None}


def check_scalar(value, family):
    CHK["generated"] += 1
    CHK["family"][family] += 1
    v = value % oracle.N
    if v == 0 or v in CHK["seen"]:
        return
    CHK["seen"].add(v)
    CHK["unique"] += 1
    CHK["muls"] += 1
    pt = oracle.mul_jac(v)
    if pt is None:
        return
    if oracle.compress(pt) == oracle.TARGET_PUBKEY:
        CHK["hits"] += 1
        print("HIT hits=%d" % CHK["hits"])
    if pt[0] % oracle.N == CHK["r"]:
        CHK["k_matches"] += 1
        print("K_X_MATCHES_R k_matches=%d" % CHK["k_matches"])
        d = oracle.inv(CHK["r"], oracle.N) * (CHK["s"] * v - CHK["z"]) \
            % oracle.N
        if 1 <= d < oracle.N:
            CHK["muls"] += 1
            pt2 = oracle.mul_jac(d)
            if pt2 is not None and \
                    oracle.compress(pt2) == oracle.TARGET_PUBKEY:
                CHK["hits"] += 1
                print("HIT hits=%d" % CHK["hits"])


def pack_width(values, width):
    acc = nbits = 0
    out = bytearray()
    for v in values:
        acc = (acc << width) | (v & ((1 << width) - 1))
        nbits += width
        while nbits >= 8:
            nbits -= 8
            out.append((acc >> nbits) & 0xFF)
        acc &= (1 << nbits) - 1 if nbits else 0
    if nbits:
        out.append((acc << (8 - nbits)) & 0xFF)
    return bytes(out)


def stream_candidates(values, family):
    packed = pack_width(values, 3)
    for st in range(0, max(1, len(packed) - 31), 16):
        window = packed[st:st + 32]
        if len(window) == 32:
            check_scalar(int.from_bytes(window, "big"), family)
    raw = bytes(values)
    for st in range(0, max(1, len(raw) - 31), 32):
        window = raw[st:st + 32]
        if len(window) == 32:
            check_scalar(int.from_bytes(window, "big"), family)
    for seq in (values, values[::-1]):
        val = 0
        for v in seq:
            val = (val * 6 + v) % oracle.N
        check_scalar(val, family)


# ------------------------------------------------------------------ main

def main():
    _header, CHK["r"], CHK["s"] = oracle.decode_signature()
    CHK["z"] = oracle.message_z(oracle.SIGNED_TEXT)
    s_bytes = bytes.fromhex(oracle.PUZZLE["signature_s_significant_hex"])
    assert len(s_bytes) == 9 and all(b % 2 == 1 for b in s_bytes)
    assert len(set(s_bytes)) == 9
    assert oracle.mul_jac(1) == oracle.G

    png_path = ROOT / "assets" / "puzzle.png"
    png_fingerprint(png_path)
    rows, width, height = s16.decode_png(png_path)
    mask, mw, mh, fg = s16.build_mask(rows, width, height)
    pixel_traces(rows, width, height, fg, mw)
    fitted, centers, coin_ok, cx0, cy0, coin_r, theta_evals = \
        s29.fit_geometry(rows, width, height, mask, mw, mh)
    cells = s29.cell_histograms(rows, fg, mw, centers, coin_ok,
                                cx0, cy0, coin_r)
    del rows, mask
    print("GEOMCHECK sign=%+d covered_expected=240/256 (seat 016)"
          % fitted["sign"])
    if fitted["sign"] != -1:
        print("DIAGNOSTIC geometry sign flipped; cell mapping void; "
              "hits=0 attempts=%d elapsed=%.2fs"
              % (theta_evals, elapsed()))
        return 0

    transcription = []
    csv_path = ROOT / "experiments" / "002-emoji-transcription" / \
        "transcription.csv"
    with open(csv_path, newline="", encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            transcription.append(rec)
    transcription.sort(key=lambda rec: int(rec["index"]))
    assert len(transcription) == 256

    items = []
    for n in range(256):
        rec = transcription[n]
        cps = [int(tok, 16) for tok in rec["codepoints_hex"].split()]
        tones = [cp - 0x1F3FA for cp in cps if 0x1F3FB <= cp <= 0x1F3FF]
        raw_tone = rec["skin_tone"].split("+")[0].strip()
        if tones:
            tone_value = sum(tones) / float(len(tones))
            tone_kind = "toned"
        elif raw_tone == "default":
            tone_value = 0.0
            tone_kind = "default"
        else:
            tone_value = None
            tone_kind = "none"
        glyph_class = classify(rec["name"], cps, tones)
        frac = SKIN_FRAC[glyph_class]
        if any(0x1F9B0 <= cp <= 0x1F9B3 for cp in cps):
            frac *= 0.88  # hair component dilutes skin area (hypothesis)
        if cps.count(0x200D) >= 2:
            frac *= 0.92  # extra ZWJ component dilutes skin (hypothesis)
        items.append({
            "n": n, "index": int(rec["index"]), "arm": rec["arm"],
            "name": rec["name"], "cps": cps, "tones": tones,
            "tone_value": tone_value, "tone_kind": tone_kind,
            "glyph_class": glyph_class, "skin_frac": frac,
            "obs": obs_stats(cells[n]["hist"]),
            "area": cells[n]["area"],
        })
    filled = [it for it in items if it["obs"] is not None]
    skin_cells = [it for it in filled if it["tone_value"] is not None]
    toned = [it for it in filled if it["tone_kind"] == "toned"]
    print("DATA filled=%d/256 skin_cells=%d toned=%d default=%d none=%d "
          "class_counts=%s"
          % (len(filled), len(skin_cells), len(toned),
             sum(1 for it in filled if it["tone_kind"] == "default"),
             sum(1 for it in filled if it["tone_kind"] == "none"),
             dict(sorted(Counter(it["glyph_class"]
                                 for it in filled).items()))))
    if len(skin_cells) < 100:
        print("DIAGNOSTIC too few skin cells; hits=0 attempts=%d "
              "elapsed=%.2fs" % (theta_evals, elapsed()))
        return 0

    # Per-class tone-vs-grey association (the lookup premise, raw).
    for glyph_class in sorted(SKIN_FRAC):
        grp = [it for it in toned if it["glyph_class"] == glyph_class]
        if len(grp) >= 8:
            rho = s16.spearman([it["tone_value"] for it in grp],
                               [it["obs"]["mean"] for it in grp])
            rho25 = s16.spearman([it["tone_value"] for it in grp],
                                 [it["obs"]["p25"] for it in grp])
            print("CLASS %-12s toned_n=%d spearman_tone_mean=%+.3f "
                  "spearman_tone_p25=%+.3f mean_grey=%.1f"
                  % (glyph_class, len(grp), rho, rho25,
                     s16.mean([it["obs"]["mean"] for it in grp])))
        else:
            print("CLASS %-12s toned_n=%d (too few for rho)"
                  % (glyph_class, len(grp)))

    # Lookup models: 6 font hypotheses x 4 conversions.
    models = []
    for font in FONTS:
        for conv in CONVERSIONS:
            preds = [predict(it, font, conv, it["tone_value"],
                             it["glyph_class"]) for it in skin_cells]
            obs_mean = [it["obs"]["mean"] for it in skin_cells]
            rho = s16.spearman([p[0] for p in preds], obs_mean)
            rho25 = s16.spearman([p[1] for p in preds],
                                 [it["obs"]["p25"] for it in skin_cells])
            rho_dark = s16.spearman(
                [p[2] for p in preds],
                [it["obs"]["dark128"] for it in skin_cells])
            mae = s16.mean([abs(p[0] - o) for p, o in zip(preds, obs_mean)])
            models.append({"font": font, "conv": conv, "rho": rho,
                           "rho25": rho25, "rho_dark": rho_dark,
                           "mae": mae, "preds": preds})
    models.sort(key=lambda m: -m["rho"])
    for rank, m in enumerate(models):
        print("MODEL rank=%d font=%s conv=%s rho_mean=%+.3f rho_p25=%+.3f "
              "rho_dark128=%+.3f mae=%.1f"
              % (rank + 1, m["font"]["name"], m["conv"], m["rho"],
                 m["rho25"], m["rho_dark"], m["mae"]))
    best = models[0]
    print("MODEL best=%s/%s rho=%+.3f note=%s"
          % (best["font"]["name"], best["conv"], best["rho"],
             best["font"]["note"]))

    # Controls: cross-fit class-only and tone-only group means.
    def crossfit_group(key_fn):
        pooled_pred, pooled_obs = [], []
        for parity in (0, 1):
            train = [it for it in skin_cells if it["index"] % 2 == parity]
            test = [it for it in skin_cells if it["index"] % 2 != parity]
            groups = {}
            for it in train:
                groups.setdefault(key_fn(it), []).append(it["obs"]["mean"])
            gmean = dict((k, s16.mean(v)) for k, v in groups.items())
            fallback = s16.mean([it["obs"]["mean"] for it in train])
            for it in test:
                pooled_pred.append(gmean.get(key_fn(it), fallback))
                pooled_obs.append(it["obs"]["mean"])
        rho = s16.spearman(pooled_pred, pooled_obs)
        mae = s16.mean([abs(p - o) for p, o in zip(pooled_pred, pooled_obs)])
        return rho, mae

    class_rho, class_mae = crossfit_group(lambda it: it["glyph_class"])
    tone_rho, tone_mae = crossfit_group(
        lambda it: int(round(it["tone_value"])))
    global_mae = s16.mean(
        [abs(it["obs"]["mean"]
             - s16.mean([x["obs"]["mean"] for x in skin_cells]))
         for it in skin_cells])
    print("CONTROL class_only rho=%+.3f mae=%.1f tone_only rho=%+.3f "
          "mae=%.1f global_mae=%.1f"
          % (class_rho, class_mae, tone_rho, tone_mae, global_mae))

    # Reversed-tone control for the best model.
    def reversed_tone(it):
        if it["tone_kind"] == "toned":
            return 6.0 - it["tone_value"]
        return it["tone_value"]

    rev_preds = [predict(it, best["font"], best["conv"],
                         reversed_tone(it), it["glyph_class"])[0]
                 for it in skin_cells]
    rev_rho = s16.spearman(rev_preds,
                           [it["obs"]["mean"] for it in skin_cells])
    print("CONTROL reversed_tone_best_model rho=%+.3f" % rev_rho)

    # Seeded permutation nulls. Tone permuted within glyph class,
    # best-of-24 selection redone per rep (honest selection null).
    rng = random.Random(SEED)
    obs_mean = [it["obs"]["mean"] for it in skin_cells]
    by_class = {}
    for i, it in enumerate(skin_cells):
        by_class.setdefault(it["glyph_class"], []).append(i)
    exceed = 0
    perm_best = []
    for _rep in range(PERM_TONE_REPS):
        perm_tone = [it["tone_value"] for it in skin_cells]
        for idxs in by_class.values():
            vals = [perm_tone[i] for i in idxs]
            rng.shuffle(vals)
            for i, v in zip(idxs, vals):
                perm_tone[i] = v
        rep_best = -2.0
        for font in FONTS:
            for conv in CONVERSIONS:
                preds = [predict(it, font, conv, perm_tone[i],
                                 it["glyph_class"])[0]
                         for i, it in enumerate(skin_cells)]
                rho = s16.spearman(preds, obs_mean)
                if rho > rep_best:
                    rep_best = rho
        perm_best.append(rep_best)
        if rep_best >= best["rho"]:
            exceed += 1
    p_perm = (exceed + 1) / float(PERM_TONE_REPS + 1)
    perm_best_sorted = sorted(perm_best)
    print("PERM tone_within_class reps=%d seed=%d exceed=%d p=%.4f "
          "null_best_rho_median=%+.3f null_best_rho_p95=%+.3f"
          % (PERM_TONE_REPS, SEED, exceed, p_perm,
             perm_best_sorted[len(perm_best_sorted) // 2],
             perm_best_sorted[int(0.95 * (len(perm_best_sorted) - 1))]))

    # Class-shuffle control for the best model.
    class_labels = [it["glyph_class"] for it in skin_cells]
    exceed_class = 0
    for _rep in range(PERM_CLASS_REPS):
        shuffled = class_labels[:]
        rng.shuffle(shuffled)
        preds = [predict(it, best["font"], best["conv"],
                         it["tone_value"], shuffled[i])[0]
                 for i, it in enumerate(skin_cells)]
        if s16.spearman(preds, obs_mean) >= best["rho"]:
            exceed_class += 1
    p_class = (exceed_class + 1) / float(PERM_CLASS_REPS + 1)
    print("PERM class_shuffle_best_model reps=%d exceed=%d p=%.4f"
          % (PERM_CLASS_REPS, exceed_class, p_class))

    gate = (best["rho"] >= GATE_MIN_RHO
            and best["rho"] - class_rho >= GATE_MIN_DELTA_CLASS
            and best["rho"] - rev_rho >= GATE_MIN_DELTA_REVERSED
            and p_perm < GATE_MAX_P)
    print("GATE verdict=%s best_rho=%+.3f delta_vs_class=%+.3f "
          "delta_reversed=%+.3f perm_p=%.4f (pre-registered: rho>=%.2f, "
          "delta_vs_class>=%.2f, delta_reversed>=%.2f, p<%.2f)"
          % ("signal" if gate else "no_signal", best["rho"],
             best["rho"] - class_rho, best["rho"] - rev_rho, p_perm,
             GATE_MIN_RHO, GATE_MIN_DELTA_CLASS,
             GATE_MIN_DELTA_REVERSED, GATE_MAX_P))

    corrected = {}
    if gate:
        # Affine calibration obs ~ a + b*pred on skin cells, then
        # invert per toned cell: tone minimising calibrated distance.
        xs = [p[0] for p in best["preds"]]
        mx, my = s16.mean(xs), s16.mean(obs_mean)
        var_x = sum((x - mx) ** 2 for x in xs)
        slope = sum((x - mx) * (y - my)
                    for x, y in zip(xs, obs_mean)) / var_x if var_x else 0.0
        intercept = my - slope * mx
        print("INVERT calibration intercept=%.2f slope=%.3f"
              % (intercept, slope))
        changes = []
        for it in items:
            if it["tone_kind"] != "toned" or it["obs"] is None:
                continue
            dists = []
            for tone in (1, 2, 3, 4, 5):
                pred = predict(it, best["font"], best["conv"],
                               float(tone), it["glyph_class"])[0]
                dists.append((abs(it["obs"]["mean"]
                                  - (intercept + slope * pred)), tone))
            dists.sort()
            best_tone = dists[0][1]
            csv_tone = int(round(it["tone_value"]))
            dist_csv = [d for d, t in dists if t == csv_tone][0]
            corrected[it["n"]] = best_tone
            if best_tone != csv_tone:
                changes.append((dist_csv - dists[0][0], it, csv_tone,
                                best_tone))
        changes.sort(key=lambda c: -c[0])
        print("INVERT toned_cells=%d changed=%d agreement=%.3f"
              % (len(corrected), len(changes),
                 1.0 - len(changes) / float(len(corrected))
                 if corrected else 0.0))
        for rank, (margin, it, csv_tone, best_tone) in \
                enumerate(changes[:16]):
            print("CORRECT rank=%d index=%d glyphclass=%s csv_tone=%d "
                  "model_tone=%d margin=%.1f name=%s"
                  % (rank + 1, it["index"], it["glyph_class"], csv_tone,
                     best_tone, margin, it["name"]))
        orig = [int(round(it["tone_value"]))
                if it["tone_kind"] == "toned" else 0 for it in items]
        variants = {}
        arr = orig[:]
        for n, tone in corrected.items():
            arr[n] = tone
        variants["corr_all"] = arr
        for k in (8, 16, 32):
            arr = orig[:]
            for _margin, it, _csv_tone, best_tone in changes[:k]:
                arr[it["n"]] = best_tone
            variants["corr_top%d" % k] = arr
        orders = [list(range(256)), list(range(255, -1, -1)),
                  list(range(0, 256, 2)) + list(range(1, 256, 2)),
                  list(range(1, 256, 2)) + list(range(0, 256, 2))]
        for arr in variants.values():
            for order in orders:
                stream_candidates([arr[i] for i in order], "tone_stream")
            compact = [arr[it["n"]] for it in items
                       if it["tone_kind"] == "toned"]
            stream_candidates(compact, "tone_compact")
            stream_candidates(compact[::-1], "tone_compact")
        # Sel-9 inside-out body with model-corrected tone modifiers.
        sel_pos = sorted(s_bytes)
        for arr in variants.values():
            bodies = [bytearray(), bytearray()]
            for pos in sel_pos:
                it = items[pos - 1]
                cps = it["cps"][:]
                if it["tone_kind"] == "toned" and arr[it["n"]] != \
                        int(round(it["tone_value"])):
                    for j, cp in enumerate(cps):
                        if 0x1F3FB <= cp <= 0x1F3FF:
                            cps[j] = 0x1F3FA + arr[it["n"]]
                            break
                low = bytes(cp & 0xFF for cp in cps)
                bodies[0] += low
                bodies[1] += low[::-1]
            for body in bodies:
                for raw in (bytes(body), bytes(body)[::-1]):
                    if len(raw) >= 32:
                        check_scalar(int.from_bytes(raw[:32], "big"),
                                     "sel9_corrected")
                        check_scalar(int.from_bytes(raw[:32], "little"),
                                     "sel9_corrected")
        print("CANDIDATES generated=%d unique=%d muls=%d k_matches=%d "
              "hits=%d by_family=%s"
              % (CHK["generated"], CHK["unique"], CHK["muls"],
                 CHK["k_matches"], CHK["hits"],
                 dict(sorted(CHK["family"].items()))))
    else:
        print("CANDIDATES generated=0 (gate failed; clean negative, "
              "no tone-corrected streams derived)")

    out_path = HERE / "toolchain_cells.csv"
    best_pred_by_n = {}
    for it, pred in zip(skin_cells, best["preds"]):
        best_pred_by_n[it["n"]] = pred[0]
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["index", "arm", "glyph_class", "tone_kind",
                         "tone_value", "area", "obs_mean", "obs_p25",
                         "obs_p50", "obs_dark128", "best_model_pred_mean",
                         "model_tone_if_gate", "name"])
        for it in items:
            obs = it["obs"] or {}
            writer.writerow([
                it["index"], it["arm"], it["glyph_class"], it["tone_kind"],
                it["tone_value"], it["area"],
                "%.2f" % obs["mean"] if obs else "",
                "%.1f" % obs["p25"] if obs else "",
                "%.1f" % obs["p50"] if obs else "",
                "%.4f" % obs["dark128"] if obs else "",
                "%.2f" % best_pred_by_n[it["n"]]
                if it["n"] in best_pred_by_n else "",
                corrected.get(it["n"], ""), it["name"]])
    attempts = theta_evals + PERM_TONE_REPS + PERM_CLASS_REPS \
        + CHK["generated"]
    print("OUTPUT wrote %s" % out_path.name)
    print("SUMMARY filled=%d skin_cells=%d models=%d best=%s/%s "
          "best_rho=%+.3f class_only_rho=%+.3f tone_only_rho=%+.3f "
          "reversed_rho=%+.3f perm_p=%.4f class_perm_p=%.4f gate=%s "
          "theta_evals=%d perm_reps=%d candidates_generated=%d "
          "unique=%d muls=%d k_matches=%d attempts=%d hits=%d "
          "elapsed=%.2fs"
          % (len(filled), len(skin_cells), len(models),
             best["font"]["name"], best["conv"], best["rho"], class_rho,
             tone_rho, rev_rho, p_perm, p_class,
             "signal" if gate else "no_signal", theta_evals,
             PERM_TONE_REPS + PERM_CLASS_REPS, CHK["generated"],
             CHK["unique"], CHK["muls"], CHK["k_matches"], attempts,
             CHK["hits"], elapsed()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
