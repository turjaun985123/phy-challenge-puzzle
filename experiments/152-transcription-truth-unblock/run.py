#!/usr/bin/env python3
"""Seat 152 transcription-truth unblock execution (Batch 16).

Mission (seat 150 ranking #2): execute whichever unblock route
seat 142 leaves open -- derive templates.json under the seat 106
contract and rerun the seat 081 gate unchanged, complete the
seat 142 independent-transcription artifact, or complete the
seat 113 human adjudication sheet with named verdicts. Glyph
claims only if a gate passes.

Honest state at design time (HEAD 887b097, read/grep only, no
local execution): seat 081 templates.json carries 0 templates,
no independent_transcription.json exists beside seat 142, and
the seat 113 verdict log is blank. This seat cannot manufacture
any of those inputs: CI is checkout plus pure-stdlib Python with
no fetch step, derivation/matching execution is forbidden
locally (CI-only law), owner verdicts are the owner's, and
invented bitmaps, labels, margins or verdicts would be
fabrication -- worse than an honest invalid gate.

So this seat executes every check that can run today and ships
the executable contract that decides the moment an artifact
lands:

  * Proven anchors re-checked as counted gates (signature,
    sel9/H, image sha256/IHDR vs data/puzzle.json, CSV shape).
    Repo state is gated, never asserted, so a changed or
    malformed input prints as a finding and exit stays 0.
    Only synthetic machinery controls assert.
  * Route T (templates): seat 081 templates.json (plus an
    optional copy beside this seat) parsed defensively;
    schema, distinct coverage against the 240-1024 G0 window,
    duplicates, provenance pin/licence/derivation tokens
    (whitespace-normalised), own-template coverage of sel9
    and suspect rows, distractor shortfall. Coverage passing
    here means READY for seat 081 G1-G5 unchanged -- it is
    not a glyph claim and thresholds are never lowered here.
  * Route I (independent artifact): presence and basic schema
    of independent_transcription.json beside seat 142 or this
    seat; seat 142 I0-I6 plus its diff bands stay authoritative.
  * Route H (human sheet): seat 113 verdict log parsed with
    whitespace/case/backtick normalisation; filled and
    complete (verdict + confidence 1-3 + blind description)
    counts split controls vs suspects. Content, not this
    seat, decides what a complete log means (seat 113 rules).
  * Synthetic controls assert the normaliser, verdict parser,
    template validator and coverage boundaries on known
    inputs. Machinery only; glyph_claims stays 0.

No oracle candidates in any band: generated=0, unique=0,
hits=0 by construction. A future repair seat, pre-registered
against a passed gate, owns any candidate generation; a hit
there prints HIT + family + role only, never a scalar/WIF.
Deterministic, pure stdlib, exit 0 on the expected honest
gate failure.
"""
import csv
import hashlib
import json
import os
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import oracle  # noqa: E402

SEL9 = (11, 41, 43, 91, 137, 161, 171, 177, 217)
SUSPECTS = (9, 30, 52, 129, 196, 232, 244)
NON_RGI = (9, 52, 244)
H_BODY_HEX = ("1dffd7ff0d400f0afcc3fdcefc0d400"
              "f0da10f3a390f77ff0d400f68fe0d080f")
FE0F = 0xFE0F
FE0F_STANDARD_BASES = {0x2639, 0x2764, 0x2620, 0x1F441, 0x26A0}
COVERAGE_MIN = 240
COVERAGE_MAX = 1024
VERDICT_VOCAB = ("CONFIRM", "DIFFER", "UNSURE", "CANNOT_LOCATE")
# Pinned stacks (seat 106). A populated artifact must name one
# pin exactly; "latest" or an unpinned version fails provenance.
PIN_TOKENS = ("v17.0.3", "2.057")
LICENCE_TOKENS = ("cc by 4.0", "sil ofl 1.1", "apache-2.0")
DERIVATION_TOKENS = ("alpha >= 128", "0.12", "16x16", "64")

GATES = []


def norm(text):
    """Whitespace-normalised lowercase text for token searches."""
    return " ".join(str(text).split()).lower()


def gate(name, ok, detail):
    GATES.append((name, bool(ok)))
    print("gate %s %s %s" % (name, "PASS" if ok else "FAIL", detail))
    return bool(ok)


def read_text(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return None


def read_json(path):
    text = read_text(path)
    if text is None:
        return None, "absent"
    try:
        return json.loads(text), "parsed"
    except ValueError:
        return None, "unparseable"


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


# --- CSV (seat 002 transcription; the conditional itself) ---

def load_rows():
    path = os.path.join(ROOT, "experiments",
                        "002-emoji-transcription",
                        "transcription.csv")
    rows = []
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            for rec in csv.DictReader(fh):
                try:
                    pos = int(str(rec.get("index", "")).strip())
                    cps = tuple(
                        int(tok, 16)
                        for tok in str(
                            rec.get("codepoints_hex", "")).split())
                except ValueError:
                    continue
                rows.append({
                    "pos": pos,
                    "arm": norm(rec.get("arm", "")).upper(),
                    "cps": cps,
                    "conf": norm(rec.get("confidence", "")),
                })
    except OSError:
        return rows
    rows.sort(key=lambda r: r["pos"])
    return rows


def fe0f_normalise(cps):
    out = []
    for i, cp in enumerate(cps):
        out.append(cp)
        if cp in FE0F_STANDARD_BASES:
            nxt = cps[i + 1] if i + 1 < len(cps) else None
            if nxt != FE0F:
                out.append(FE0F)
    return tuple(out)


def sel9_body(by_pos, normalise):
    out = b""
    for pos in SEL9:
        row = by_pos.get(pos)
        if row is None:
            return b""
        cps = row["cps"]
        if normalise:
            cps = fe0f_normalise(cps)
        out += bytes(cp & 0xFF for cp in cps)
    return out


def anchor_gates(rows):
    by_pos = dict((r["pos"], r) for r in rows)
    try:
        header, _r, s_val = oracle.decode_signature()
        s_bytes = list(s_val.to_bytes(9, "big"))
    except Exception as exc:  # defensive: print, never crash CI
        header, s_bytes = None, []
        print("anchor_error=%s" % type(exc).__name__)
    gate("A1_signature_sel9",
         header == 39 and sorted(s_bytes) == list(SEL9)
         and len(set(s_bytes)) == len(s_bytes) == 9
         and all(b % 2 == 1 for b in s_bytes),
         "header=%s s_bytes=%s" % (
             header, ",".join(str(b) for b in s_bytes)))
    positions = [r["pos"] for r in rows]
    arms = {}
    for r in rows:
        arms[r["arm"]] = arms.get(r["arm"], 0) + 1
    parity_ok = all(
        r["arm"] == ("A" if r["pos"] % 2 == 1 else "B")
        for r in rows)
    gate("A2_csv_shape",
         positions == list(range(1, len(rows) + 1))
         and len(rows) == 256 and parity_ok
         and arms.get("A", 0) == arms.get("B", 0),
         "rows=%d arms=%s parity_ok=%s" % (len(rows), arms, parity_ok))
    raw = sel9_body(by_pos, False)
    normalised = sel9_body(by_pos, True)
    h_body = bytes.fromhex(H_BODY_HEX)
    body = raw if raw == h_body else normalised
    on_curve = False
    if body == h_body:
        try:
            point = oracle.decompress(b"\x03" + body)
            on_curve = oracle.compress(point) == b"\x03" + body
        except Exception:
            on_curve = False
    gate("A3_sel9_h_anchor",
         body == h_body and on_curve and b"\x03" + body
         != oracle.TARGET_PUBKEY,
         "raw_len=%d normalised_len=%d h_match=%s on_curve=%s" % (
             len(raw), len(normalised), body == h_body, on_curve))
    gate("A4_suspects_disjoint_sel9",
         not set(SUSPECTS) & set(SEL9)
         and set(NON_RGI) <= set(SUSPECTS),
         "suspects=%s non_rgi=%s" % (
             ",".join(str(p) for p in SUSPECTS),
             ",".join(str(p) for p in NON_RGI)))
    puzzle, state = read_json(os.path.join(ROOT, "data", "puzzle.json"))
    image_ok = False
    detail = "puzzle_json=%s" % state
    if isinstance(puzzle, dict):
        image = puzzle.get("image") or {}
        img_path = os.path.join(ROOT, str(image.get("file", "")))
        try:
            with open(img_path, "rb") as fh:
                img = fh.read()
        except OSError:
            img = b""
        dims = (0, 0)
        if len(img) >= 24 and img[12:16] == b"IHDR":
            dims = struct.unpack(">II", img[16:24])
        image_ok = (
            img[:8] == b"\x89PNG\r\n\x1a\n"
            and dims == (image.get("width"), image.get("height"))
            and hashlib.sha256(img).hexdigest()
            == norm(image.get("sha256", ""))
            and image.get("emoji_count_claim") == 256)
        detail = "dims=%sx%s sha_match=%s bytes=%d" % (
            dims[0], dims[1],
            bool(img) and hashlib.sha256(img).hexdigest()
            == norm(image.get("sha256", "")), len(img))
    gate("A5_image_anchor", image_ok, detail)
    return by_pos


# --- Route T: rendered templates (seats 081/106) ---

def template_entry_valid(entry):
    if not isinstance(entry, dict):
        return False
    cps = entry.get("cps")
    if not isinstance(cps, list) or not 1 <= len(cps) <= 16:
        return False
    for cp in cps:
        if not isinstance(cp, int) or isinstance(cp, bool):
            return False
        if not 0 <= cp <= 0x10FFFF or 0xD800 <= cp <= 0xDFFF:
            return False
    bits = entry.get("bits_hex")
    if not isinstance(bits, str) or len(bits.strip()) != 64:
        return False
    try:
        int(bits.strip(), 16)
    except ValueError:
        return False
    aspect = entry.get("aspect")
    return is_number(aspect) and 0.05 < float(aspect) < 20


def coverage_ok(distinct):
    return COVERAGE_MIN <= distinct <= COVERAGE_MAX


def template_route(by_pos, rows):
    candidates = [
        os.path.join(ROOT, "experiments",
                     "081-rendered-template-ground-truth",
                     "templates.json"),
        os.path.join(HERE, "templates.json"),
    ]
    best = None
    for path in candidates:
        doc, state = read_json(path)
        text = read_text(path) or ""
        entries = []
        if isinstance(doc, dict) and isinstance(
                doc.get("templates"), list):
            entries = doc["templates"]
        valid = [e for e in entries if template_entry_valid(e)]
        distinct = set(tuple(e["cps"]) for e in valid)
        report = {
            "path": os.path.relpath(path, ROOT),
            "state": state,
            "entries": len(entries),
            "valid": len(valid),
            "invalid": len(entries) - len(valid),
            "distinct": len(distinct),
            "duplicates": len(valid) - len(distinct),
            "distinct_set": distinct,
            "text_norm": norm(text),
            "format": norm(doc.get("format", ""))
            if isinstance(doc, dict) else "",
            "status": norm(doc.get("status", ""))
            if isinstance(doc, dict) else "",
        }
        print("templates_file=%s state=%s entries=%d valid=%d "
              "invalid=%d distinct=%d duplicates=%d format=%s "
              "status=%s" % (
                  report["path"], state, report["entries"],
                  report["valid"], report["invalid"],
                  report["distinct"], report["duplicates"],
                  report["format"] or "none",
                  report["status"] or "none"))
        if best is None or report["distinct"] > best["distinct"]:
            best = report
    distinct_rows = set(r["cps"] for r in rows if r["cps"])
    shortfall = max(0, COVERAGE_MIN - len(distinct_rows))
    sel9_covered = sum(
        1 for p in SEL9
        if p in by_pos and by_pos[p]["cps"] in best["distinct_set"])
    suspect_covered = sum(
        1 for p in SUSPECTS
        if p in by_pos and by_pos[p]["cps"] in best["distinct_set"])
    print("row_sequences_distinct=%d distractor_shortfall=%d "
          "sel9_own_template=%d/%d suspect_own_template=%d/%d" % (
              len(distinct_rows), shortfall, sel9_covered, len(SEL9),
              suspect_covered, len(SUSPECTS)))
    text_norm = best["text_norm"]
    pin_ok = any(tok in text_norm for tok in PIN_TOKENS)
    licence_ok = any(tok in text_norm for tok in LICENCE_TOKENS)
    derivation_ok = all(tok in text_norm for tok in DERIVATION_TOKENS)
    gate("T1_template_coverage", coverage_ok(best["distinct"]),
         "distinct=%d window=%d-%d" % (
             best["distinct"], COVERAGE_MIN, COVERAGE_MAX))
    gate("T2_template_schema",
         best["entries"] > 0 and best["invalid"] == 0
         and best["duplicates"] == 0,
         "entries=%d invalid=%d duplicates=%d" % (
             best["entries"], best["invalid"], best["duplicates"]))
    gate("T3_template_provenance",
         pin_ok and licence_ok and derivation_ok
         and best["distinct"] > 0,
         "pin_ok=%s licence_ok=%s derivation_tokens_ok=%s" % (
             pin_ok, licence_ok, derivation_ok))
    ready = (coverage_ok(best["distinct"]) and best["invalid"] == 0
             and best["duplicates"] == 0 and pin_ok and licence_ok
             and derivation_ok)
    return ready, best["distinct"]


# --- Route I: independent transcription artifact (seat 142) ---

def independent_route():
    candidates = [
        os.path.join(ROOT, "experiments",
                     "142-independent-transcription",
                     "independent_transcription.json"),
        os.path.join(HERE, "independent_transcription.json"),
    ]
    present = 0
    ready = False
    for path in candidates:
        doc, state = read_json(path)
        rows = []
        if isinstance(doc, dict) and isinstance(doc.get("rows"), list):
            rows = doc["rows"]
        margins = sum(
            1 for r in rows
            if isinstance(r, dict) and is_number(r.get("margin")))
        fmt = norm(doc.get("format", "")) if isinstance(doc, dict) else ""
        if state != "absent":
            present += 1
        print("independent_file=%s state=%s format=%s rows=%d "
              "numeric_margins=%d" % (
                  os.path.relpath(path, ROOT), state,
                  fmt or "none", len(rows), margins))
        if (fmt == "seat142-independent-transcription-v1"
                and len(rows) == 256 and margins == 256):
            ready = True
    gate("I1_independent_artifact_basic", ready,
         "present=%d basic_schema_ready=%s "
         "authoritative_gates=seat142_I0_I6_diff_bands" % (
             present, ready))
    return ready, present


# --- Route H: human adjudication sheet (seat 113) ---

def parse_verdict_log(lines):
    """Parse ROW-NNN table rows. Returns {pos: record} where a
    record is complete iff verdict in vocab, confidence 1-3 and
    a non-empty blind description are all present. Whitespace,
    case and backticks are normalised; blank cells stay blank.
    If a verdict-log heading exists, only rows after it count:
    the sheet tables above it reuse the same ROW ids with
    different columns and must never masquerade as verdicts."""
    lines = list(lines)
    for idx, line in enumerate(lines):
        stripped = str(line).strip()
        if stripped.startswith("#") and "verdict log" in norm(stripped):
            lines = lines[idx + 1:]
            break
    records = {}
    for line in lines:
        cells = [c.strip().strip("`").strip()
                 for c in str(line).strip().strip("|").split("|")]
        if not cells or not norm(cells[0]).startswith("row-"):
            continue
        try:
            pos = int(norm(cells[0]).split("-", 1)[1])
        except (ValueError, IndexError):
            continue
        verdict = norm(cells[1]).upper() if len(cells) > 1 else ""
        confidence = norm(cells[2]) if len(cells) > 2 else ""
        description = norm(cells[3]) if len(cells) > 3 else ""
        records[pos] = {
            "verdict": verdict,
            "filled": verdict in VERDICT_VOCAB,
            "complete": (verdict in VERDICT_VOCAB
                         and confidence in ("1", "2", "3")
                         and bool(description)),
        }
    return records


def human_route():
    path = os.path.join(ROOT, "experiments",
                        "113-human-adjudication-sheet",
                        "ADJUDICATION.md")
    text = read_text(path)
    records = parse_verdict_log(text.splitlines()) if text else {}
    expected = set(SEL9) | set(SUSPECTS)
    filled = [p for p, r in records.items() if r["filled"]]
    complete = [p for p, r in records.items() if r["complete"]]
    controls_complete = [p for p in complete if p in SEL9]
    suspects_complete = [p for p in complete if p in SUSPECTS]
    by_verdict = {}
    for r in records.values():
        if r["filled"]:
            by_verdict[r["verdict"]] = by_verdict.get(r["verdict"], 0) + 1
    print("adjudication_sheet=%s rows=%d expected=%d filled=%d "
          "complete=%d controls_complete=%d/%d "
          "suspects_complete=%d/%d by_verdict=%s" % (
              "present" if text else "absent", len(records),
              len(expected), len(filled), len(complete),
              len(controls_complete), len(SEL9),
              len(suspects_complete), len(SUSPECTS), by_verdict))
    gate("H1_sheet_covers_controls_suspects",
         set(records) == expected,
         "sheet_rows=%d expected=%d" % (len(records), len(expected)))
    ready = set(records) == expected and len(complete) == len(expected)
    gate("H2_human_verdicts_complete", ready,
         "complete=%d/%d filled=%d" % (
             len(complete), len(expected), len(filled)))
    return ready, len(complete), len(expected)


# --- Synthetic machinery controls (asserted; no glyph claim) ---

def synthetic_controls():
    assert norm("  Alpha\t>=\n 128 ") == "alpha >= 128"
    assert norm("") == "" and norm(None) == "none"
    assert not coverage_ok(COVERAGE_MIN - 1)
    assert coverage_ok(COVERAGE_MIN) and coverage_ok(COVERAGE_MAX)
    assert not coverage_ok(COVERAGE_MAX + 1)
    good = {"cps": [0x1F600], "bits_hex": "0" * 64, "aspect": 1.0}
    assert template_entry_valid(good)
    for bad in ({"cps": [], "bits_hex": "0" * 64, "aspect": 1.0},
                {"cps": [0x110000], "bits_hex": "0" * 64,
                 "aspect": 1.0},
                {"cps": [0x1F600], "bits_hex": "0" * 63,
                 "aspect": 1.0},
                {"cps": [0x1F600], "bits_hex": "z" * 64,
                 "aspect": 1.0},
                {"cps": [0x1F600], "bits_hex": "0" * 64,
                 "aspect": True},
                {"cps": [True], "bits_hex": "0" * 64, "aspect": 1.0},
                "not-a-dict"):
        assert not template_entry_valid(bad)
    sample = [
        "| ROW-011 | 11 | A | sheet table, not a verdict |",
        "## Verdict log (owner fills)",
        "| ID | Verdict | Confidence 1-3 | Blind description |",
        "| ROW-011 |  `confirm`  | 2 |  smiling   face |",
        "| ROW-009 | DIFFER | 3 | two figures |",
        "| ROW-030 | | | |",
        "| ROW-052 | UNSURE | 9 | located |",
        "not a table row",
    ]
    recs = parse_verdict_log(sample)
    assert set(recs) == {11, 9, 30, 52}
    assert recs[11]["complete"] and recs[9]["complete"]
    assert not recs[30]["filled"] and not recs[30]["complete"]
    assert recs[52]["filled"] and not recs[52]["complete"]
    print("synthetic_controls ok=True normaliser=3 coverage=4 "
          "template_validator=8 verdict_parser=4 glyph_claims=0")


def main():
    start = time.time()
    print("seat=152 transcription_truth_unblock generated=0 "
          "unique=0 hits=0 glyph_claims=0")
    synthetic_controls()
    rows = load_rows()
    by_pos = anchor_gates(rows)
    templates_ready, template_distinct = template_route(by_pos, rows)
    independent_ready, independent_present = independent_route()
    human_ready, human_complete, human_expected = human_route()

    reasons = []
    if template_distinct == 0:
        reasons.append("templates_0_no_rendered_set_in_repo")
    elif not templates_ready:
        reasons.append("templates_present_but_contract_incomplete")
    if independent_present == 0:
        reasons.append("independent_artifact_absent")
    elif not independent_ready:
        reasons.append("independent_artifact_basic_schema_incomplete")
    if not human_ready:
        reasons.append("human_verdicts_incomplete_%d_of_%d" % (
            human_complete, human_expected))
    reasons.append("ci_stdlib_no_fetch_cannot_obtain_glyph_set")
    reasons.append("seat_may_not_execute_derivation_locally")
    reasons.append("owner_verdicts_cannot_be_manufactured")

    if templates_ready:
        verdict = "READY_FOR_SEAT081_G1_G5"
    elif independent_ready:
        verdict = "READY_FOR_SEAT142_DIFF"
    elif human_ready:
        verdict = "HUMAN_VERDICTS_COMPLETE"
    else:
        verdict = "invalid"
    passed = sum(1 for _n, ok in GATES if ok)
    print("GATE %s reasons=%s" % (verdict, ",".join(reasons)))
    print("transcription_truth=%s" % (
        "NOT_ESTABLISHED" if verdict == "invalid"
        else "PENDING_AUTHORITATIVE_GATE"))
    print("unblock_route_T=fetch_one_pinned_stack_twemoji_v17.0.3_"
          "or_noto_2.057_derive_240_1024_templates_per_seat106_"
          "commit_seat081_templates_json_rerun_G0_G5_unchanged")
    print("unblock_route_I=match_256_cells_blind_commit_seat142_"
          "independent_transcription_json_with_margins_rerun_"
          "seat142_I0_I6_diff_bands_unchanged")
    print("unblock_route_H=owner_fills_seat113_verdict_log_"
          "controls_first_blind_then_suspects_verbatim_16_of_16")
    print("SUMMARY seat=152 verdict=%s gates_pass=%d gates_total=%d "
          "templates_distinct=%d independent_present=%d "
          "human_complete=%d/%d generated=0 unique=0 hits=0 "
          "glyph_claims=0 elapsed=%.3fs" % (
              verdict, passed, len(GATES), template_distinct,
              independent_present, human_complete, human_expected,
              time.time() - start))
    return 0


if __name__ == "__main__":
    sys.exit(main())
