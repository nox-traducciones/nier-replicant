#!/usr/bin/env python3
"""Adapter for NieR Replicant (PS3, BLJM60223) <-> loc-kit common JSONL format.

Commands:
    python3 tools/adapter.py export       Export all 112 PS3 Japanese text files to ../local/nier-replicant/source.jsonl
    python3 tools/adapter.py import       Build the 112 PS3 text files from translation/ (or --pseudo)
    python3 tools/adapter.py roundtrip    Verify byte-for-byte identical export -> import across all 112 files
    python3 tools/adapter.py patch-sdat   Patch built text files (and optionally Western font) into STABLE.SDAT
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCAL = ROOT.parent / "local" / "nier-replicant"
PS3_EXTRACTED = LOCAL / "ps3" / "extracted"
PS3_SDAT_DEFAULT = LOCAL / "ps3" / "PS3_GAME" / "USRDIR" / "MEDIA" / "STABLE.SDAT"
SOURCE_JSONL = LOCAL / "source.jsonl"
TRANSLATION_DIR = ROOT / "translation"

TAG_RX = re.compile(r"<[^>\r\n\t]+>|%%")


def _split_tsv_crlf(raw: bytes) -> tuple[list[list[str]], bool]:
    """Split a UTF-8 CRLF TSV file preserving in-cell \\n and trailing CRLF info."""
    text = raw.decode("utf-8")
    trailing = text.endswith("\r\n")
    body = text[:-2] if trailing else text
    rows = [r.split("\t") for r in body.split("\r\n")] if body else []
    return rows, trailing


def _join_tsv_crlf(rows: list[list[str]], trailing: bool) -> bytes:
    body = "\r\n".join("\t".join(r) for r in rows)
    if trailing:
        body += "\r\n"
    return body.encode("utf-8")


def _txd_prefix(rid: str) -> str:
    """Classify a TEXT/NIER_TEXT.TXD numeric ID into a common REPO.md section prefix."""
    n = int(rid)
    if (2_000_000 <= n < 2_400_000) or (3_000_000 <= n < 4_000_000) or (5_000_000 <= n < 6_000_000) or (8_000_000 <= n < 9_000_000):
        return "items/nier_text"
    if (4_000_000 <= n < 5_000_000) or (6_400_000 <= n < 6_500_000):
        return "places/nier_text"
    if (2_400_000 <= n < 2_600_000) or (7_000_000 <= n < 8_000_000) or (11_000_000 <= n < 14_000_000):
        return "quests/nier_text"
    return "ui/nier_text"


def _load_talker_names(ps3_dir: Path) -> dict[str, str]:
    """Load talker ID -> Japanese name from TALKER_NAME.PS3.TND for speaker metadata."""
    p = ps3_dir / "TEXT/TALK_TEXT/TALKER_NAME.PS3.TND"
    rows, _ = _split_tsv_crlf(p.read_bytes())
    out = {}
    for r in rows:
        if len(r) >= 2 and r[0].strip() and r[1].strip():
            out[r[0].strip()] = r[1].strip()
    return out


def _list_ps3_text_files(ps3_dir: Path) -> list[str]:
    """Return all 112 PS3 CPK-relative text file paths in deterministic order."""
    files = [
        "TEXT/NIER_TEXT.TXD",
        "TEXT/TALK_TEXT/TALKER_NAME.PS3.TND",
        "TEXT/INFO_TEXT/INFOWINDOW.JA.INW",
        "TEXT/RADIO_TEXT/RADIO_A.JA.RAW",
        "TEXT/RADIO_TEXT/RADIO_B.JA.RAW",
        "TEXT/TALK_TEXT/TALK_A.JA.PS3.TKD",
        "TEXT/TALK_TEXT/TALK_B.JA.PS3.TKD",
        "TEXT/TALK_TEXT/TALK_C.JA.PS3.TKD",
        "TEXT/TALK_TEXT/TALK_D.JA.PS3.TKD",
        "TEXT/TALK_TEXT/TALK_COMMON.JA.PS3.TKD",
        "TEXT/CAPTION_TEXT/CAPTION_SCRIPT.JA.PS3.CAP",
    ]
    cap_dir = ps3_dir / "EVENT/CAPTION"
    for p in sorted(cap_dir.glob("*.JA.PS3.CAP")):
        files.append(f"EVENT/CAPTION/{p.name}")
    return files


def export_source(ps3_dir: Path = PS3_EXTRACTED, out_path: Path = SOURCE_JSONL) -> int:
    """Export all 112 PS3 Japanese text files to loc-kit common JSONL format."""
    talkers = _load_talker_names(ps3_dir)
    items: list[dict] = []

    # 1. TEXT/NIER_TEXT.TXD
    rows, _ = _split_tsv_crlf((ps3_dir / "TEXT/NIER_TEXT.TXD").read_bytes())
    for r in rows:
        if len(r) < 2 or not r[1].strip():
            continue
        rid, jp = r[0], r[1]
        items.append({"key": f"{_txd_prefix(rid)}#{rid}", "ja": jp})

    # 2. TEXT/TALK_TEXT/TALKER_NAME.PS3.TND
    rows, _ = _split_tsv_crlf((ps3_dir / "TEXT/TALK_TEXT/TALKER_NAME.PS3.TND").read_bytes())
    for r in rows:
        if len(r) < 2 or not r[1].strip():
            continue
        items.append({"key": f"ui/talker_name#{r[0]}", "ja": r[1]})

    # 3. TEXT/INFO_TEXT/INFOWINDOW.JA.INW
    rows, _ = _split_tsv_crlf((ps3_dir / "TEXT/INFO_TEXT/INFOWINDOW.JA.INW").read_bytes())
    cur_bid = ""
    for idx, r in enumerate(rows):
        if r[0].strip():
            cur_bid = r[0].strip()
        tag = r[4].strip() if len(r) > 4 else ""
        note = f"block={cur_bid} tag={tag}" if tag else f"block={cur_bid}"
        if len(r) > 12 and r[12].strip():
            items.append({"key": f"ui/infowindow#R{idx:04d}_title", "ja": r[12], "note": note})
        if len(r) > 13 and r[13].strip():
            items.append({"key": f"ui/infowindow#R{idx:04d}_body", "ja": r[13], "note": note})

    # 4. RADIO_A, RADIO_B
    for part, key_file in (("A", "story/radio_a"), ("B", "story/radio_b")):
        rows, _ = _split_tsv_crlf((ps3_dir / f"TEXT/RADIO_TEXT/RADIO_{part}.JA.RAW").read_bytes())
        cur_bid = ""
        for idx, r in enumerate(rows):
            if r[0].strip():
                cur_bid = r[0].strip()
            if len(r) <= 11 or not r[11].strip():
                continue
            tag = r[4].strip()
            spk = talkers.get(r[10].strip())
            entry = {"key": f"{key_file}#R{idx:04d}", "ja": r[11]}
            if spk:
                entry["speaker"] = spk
            entry["note"] = f"block={cur_bid} tag={tag}" if tag else f"block={cur_bid}"
            items.append(entry)

    # 5. TALK_A, TALK_B, TALK_C, TALK_D, TALK_COMMON
    for fname, key_file in [
        ("TALK_A.JA.PS3.TKD", "story/talk_a"),
        ("TALK_B.JA.PS3.TKD", "story/talk_b"),
        ("TALK_C.JA.PS3.TKD", "story/talk_c"),
        ("TALK_D.JA.PS3.TKD", "story/talk_d"),
        ("TALK_COMMON.JA.PS3.TKD", "story/talk_common"),
    ]:
        rows, _ = _split_tsv_crlf((ps3_dir / "TEXT/TALK_TEXT" / fname).read_bytes())
        cur_bid = ""
        for idx, r in enumerate(rows):
            if r[0].strip():
                cur_bid = r[0].strip()
            if len(r) <= 15 or not r[15].strip():
                continue
            tag = r[5].strip()
            spk = talkers.get(r[14].strip())
            entry = {"key": f"{key_file}#R{idx:04d}", "ja": r[15]}
            if spk:
                entry["speaker"] = spk
            entry["note"] = f"block={cur_bid} tag={tag}" if tag else f"block={cur_bid}"
            items.append(entry)

    # 6. TEXT/CAPTION_TEXT/CAPTION_SCRIPT.JA.PS3.CAP
    rows, _ = _split_tsv_crlf((ps3_dir / "TEXT/CAPTION_TEXT/CAPTION_SCRIPT.JA.PS3.CAP").read_bytes())
    cur_bid = ""
    for idx, r in enumerate(rows):
        if r[0].strip():
            cur_bid = r[0].strip()
        if len(r) <= 9 or not r[9].strip():
            continue
        items.append({"key": f"story/caption_script#R{idx:04d}", "ja": r[9], "note": f"block={cur_bid}"})

    # 7. EVENT/CAPTION/*.JA.PS3.CAP (101 files)
    for p in sorted((ps3_dir / "EVENT/CAPTION").glob("*.JA.PS3.CAP")):
        stem = p.name.replace(".JA.PS3.CAP", "")
        rows, _ = _split_tsv_crlf(p.read_bytes())
        cur_bid = ""
        for idx, r in enumerate(rows):
            if r[0].strip():
                cur_bid = r[0].strip()
            if len(r) <= 9 or not r[9].strip():
                continue
            items.append({
                "key": f"story/event_captions#{stem}_R{idx:04d}",
                "ja": r[9],
                "note": f"file={stem} block={cur_bid}",
            })

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    return len(items)


def load_translations(trans_dir: Path = TRANSLATION_DIR) -> dict[str, str]:
    out = {}
    if not trans_dir.exists():
        return out
    for p in sorted(trans_dir.rglob("*.jsonl")):
        with p.open("r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    obj = json.loads(line)
                    out[obj["key"]] = obj["es"]
    return out


def pseudolocalize(text: str) -> str:
    """Expand text and inject Spanish diacritics/punctuation while preserving tags and newlines."""
    def _pseudo_line(line: str) -> str:
        # Split around tags so tags stay 100% intact
        parts = TAG_RX.split(line)
        tags = TAG_RX.findall(line)
        out = []
        accented = "áéíóúñüÁÉÍÓÚÑÜ"
        for i, seg in enumerate(parts):
            if seg.strip():
                # Build an expanded visible Latin string with Spanish chars (~1.35x length)
                n = max(4, int(len(seg) * 1.4))
                sample = "¡¿" + "".join(accented[k % len(accented)] for k in range(min(6, n)))
                pad_len = max(0, n - len(sample) - 2)
                filler = ("x" * pad_len)
                # Insert spaces every 7 chars so word-wrap can be observed
                spaced = " ".join(filler[j : j + 7] for j in range(0, len(filler), 7)) if filler else ""
                chunk = f"[{sample}{(' ' + spaced) if spaced else ''}?!]"
                out.append(chunk)
            else:
                out.append(seg)
            if i < len(tags):
                out.append(tags[i])
        return "".join(out)

    return "\n".join(_pseudo_line(ln) for ln in text.split("\n"))


FIXED_TEXT_FILES = (
    "TEXT/NIER_TEXT.TXD",
    "TEXT/TALK_TEXT/TALKER_NAME.PS3.TND",
    "TEXT/INFO_TEXT/INFOWINDOW.JA.INW",
    "TEXT/RADIO_TEXT/RADIO_A.JA.RAW",
    "TEXT/RADIO_TEXT/RADIO_B.JA.RAW",
    "TEXT/TALK_TEXT/TALK_A.JA.PS3.TKD",
    "TEXT/TALK_TEXT/TALK_B.JA.PS3.TKD",
    "TEXT/TALK_TEXT/TALK_C.JA.PS3.TKD",
    "TEXT/TALK_TEXT/TALK_D.JA.PS3.TKD",
    "TEXT/TALK_TEXT/TALK_COMMON.JA.PS3.TKD",
    "TEXT/CAPTION_TEXT/CAPTION_SCRIPT.JA.PS3.CAP",
)


def build_ps3_files_from_blobs(
    blobs: dict[str, bytes],
    translations: dict[str, str] | None = None,
    pseudo: bool = False,
) -> dict[str, bytes]:
    """Rebuild all 112 PS3 text files in memory from raw CPK blobs + translations."""
    tr = translations or {}
    built: dict[str, bytes] = {}
    by_upper = {k.upper(): v for k, v in blobs.items()}

    def get_blob(rel: str) -> bytes:
        data = by_upper.get(rel.upper())
        if data is None:
            raise KeyError(f"Falta el archivo esperado en el juego: {rel}")
        return data

    def resolve(key: str, orig: str) -> str:
        if pseudo:
            return pseudolocalize(orig)
        val = tr.get(key)
        if val is None:
            return orig
        if "\t" in val or "\r" in val:
            raise ValueError(f"Illegal TAB or CR in translation for {key!r}")
        return val

    # 1. TEXT/NIER_TEXT.TXD
    rel = "TEXT/NIER_TEXT.TXD"
    rows, trailing = _split_tsv_crlf(get_blob(rel))
    for r in rows:
        if len(r) >= 2 and r[1].strip():
            key = f"{_txd_prefix(r[0])}#{r[0]}"
            r[1] = resolve(key, r[1])
    built[rel] = _join_tsv_crlf(rows, trailing)

    # 2. TEXT/TALK_TEXT/TALKER_NAME.PS3.TND
    rel = "TEXT/TALK_TEXT/TALKER_NAME.PS3.TND"
    rows, trailing = _split_tsv_crlf(get_blob(rel))
    for r in rows:
        if len(r) >= 2 and r[1].strip():
            r[1] = resolve(f"ui/talker_name#{r[0]}", r[1])
    built[rel] = _join_tsv_crlf(rows, trailing)

    # 3. TEXT/INFO_TEXT/INFOWINDOW.JA.INW
    rel = "TEXT/INFO_TEXT/INFOWINDOW.JA.INW"
    rows, trailing = _split_tsv_crlf(get_blob(rel))
    for idx, r in enumerate(rows):
        if len(r) > 12 and r[12].strip():
            r[12] = resolve(f"ui/infowindow#R{idx:04d}_title", r[12])
        if len(r) > 13 and r[13].strip():
            r[13] = resolve(f"ui/infowindow#R{idx:04d}_body", r[13])
    built[rel] = _join_tsv_crlf(rows, trailing)

    # 4. RADIO
    for part, key_file in (("A", "story/radio_a"), ("B", "story/radio_b")):
        rel = f"TEXT/RADIO_TEXT/RADIO_{part}.JA.RAW"
        rows, trailing = _split_tsv_crlf(get_blob(rel))
        for idx, r in enumerate(rows):
            if len(r) > 11 and r[11].strip():
                r[11] = resolve(f"{key_file}#R{idx:04d}", r[11])
        built[rel] = _join_tsv_crlf(rows, trailing)

    # 5. TALK
    for fname, key_file in [
        ("TALK_A.JA.PS3.TKD", "story/talk_a"),
        ("TALK_B.JA.PS3.TKD", "story/talk_b"),
        ("TALK_C.JA.PS3.TKD", "story/talk_c"),
        ("TALK_D.JA.PS3.TKD", "story/talk_d"),
        ("TALK_COMMON.JA.PS3.TKD", "story/talk_common"),
    ]:
        rel = f"TEXT/TALK_TEXT/{fname}"
        rows, trailing = _split_tsv_crlf(get_blob(rel))
        for idx, r in enumerate(rows):
            if len(r) > 15 and r[15].strip():
                r[15] = resolve(f"{key_file}#R{idx:04d}", r[15])
        built[rel] = _join_tsv_crlf(rows, trailing)

    # 6. CAPTION_SCRIPT
    rel = "TEXT/CAPTION_TEXT/CAPTION_SCRIPT.JA.PS3.CAP"
    rows, trailing = _split_tsv_crlf(get_blob(rel))
    for idx, r in enumerate(rows):
        if len(r) > 9 and r[9].strip():
            r[9] = resolve(f"story/caption_script#R{idx:04d}", r[9])
    built[rel] = _join_tsv_crlf(rows, trailing)

    # 7. EVENT/CAPTION/*.JA.PS3.CAP
    cap_keys = sorted(
        k for k in blobs
        if k.upper().startswith("EVENT/CAPTION/") and k.upper().endswith(".JA.PS3.CAP")
    )
    for rel in cap_keys:
        fname = rel.split("/")[-1]
        stem = fname[:-len(".JA.PS3.CAP")]
        rows, trailing = _split_tsv_crlf(blobs[rel])
        for idx, r in enumerate(rows):
            if len(r) > 9 and r[9].strip():
                r[9] = resolve(f"story/event_captions#{stem}_R{idx:04d}", r[9])
        built[rel] = _join_tsv_crlf(rows, trailing)

    return built


def build_ps3_files(
    ps3_dir: Path = PS3_EXTRACTED,
    translations: dict[str, str] | None = None,
    pseudo: bool = False,
) -> dict[str, bytes]:
    """Rebuild all 112 PS3 text files in memory from an extracted directory."""
    blobs = {rel: (ps3_dir / rel).read_bytes() for rel in _list_ps3_text_files(ps3_dir)}
    return build_ps3_files_from_blobs(blobs, translations=translations, pseudo=pseudo)


def build_ps3_files_from_sdat(
    sdat_path: Path,
    translations: dict[str, str],
    use_western_font: bool = False,
    pseudo: bool = False,
    base_offset: int = 0,
) -> dict[str, bytes]:
    """Read original text files directly from STABLE.SDAT (standalone or inside an ISO) and apply translations."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from cpk import CpkArchive
    from sdat import SdatReader

    needed_fixed = {p.upper() for p in FIXED_TEXT_FILES}
    blobs: dict[str, bytes] = {}
    western_fonts: dict[str, bytes] = {}
    with SdatReader(sdat_path, base_offset=base_offset) as sr:
        cpk = CpkArchive(sr)
        for e in cpk.entries:
            up = e["path"].upper()
            if up in needed_fixed or (up.startswith("EVENT/CAPTION/") and up.endswith(".JA.PS3.CAP")):
                blobs[e["path"]] = cpk.read_entry(e, decompress=True)
            elif use_western_font and up == "FONT/FONT_MAIN.PS3.BIN":
                western_fonts["FONT/FONT_MAIN_JP.PS3.BIN"] = cpk.read_entry(e, decompress=False)
            elif use_western_font and up == "FONT/FONT_VRAM.PS3.BIN":
                western_fonts["FONT/FONT_VRAM_JP.PS3.BIN"] = cpk.read_entry(e, decompress=False)

    missing = sorted(p for p in FIXED_TEXT_FILES if p.upper() not in {k.upper() for k in blobs})
    if missing:
        raise ValueError(
            "Este STABLE.SDAT no corresponde a NieR Replicant japonés para PS3 (BLJM60223); "
            f"faltan archivos esperados ({missing[0]})."
        )
    built = build_ps3_files_from_blobs(blobs, translations=translations, pseudo=pseudo)
    if use_western_font:
        if len(western_fonts) != 2:
            raise ValueError("No se encontraron las fuentes occidentales dentro de STABLE.SDAT.")
        built.update(western_fonts)
    return built


def verify_roundtrip(ps3_dir: Path = PS3_EXTRACTED) -> bool:
    """Export source.jsonl, import back using the exported `ja` texts, and assert 100% byte identity."""
    n = export_source(ps3_dir, SOURCE_JSONL)
    # Build identity translation map directly from exported source.jsonl
    ident = {}
    with SOURCE_JSONL.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            ident[obj["key"]] = obj["ja"]
    rebuilt = build_ps3_files(ps3_dir, translations=ident, pseudo=False)
    mismatches = []
    for rel, data in sorted(rebuilt.items()):
        orig = (ps3_dir / rel).read_bytes()
        if data != orig:
            mismatches.append((rel, len(orig), len(data)))
    print(f"Exported {n} entries -> rebuilt {len(rebuilt)} PS3 files.")
    if mismatches:
        print(f"ROUNDTRIP FAILED: {len(mismatches)} mismatches:")
        for m in mismatches[:10]:
            print(" ", m)
        return False
    digest = hashlib.sha256(b"".join(rebuilt[k] for k in sorted(rebuilt))).hexdigest()
    print(f"ROUNDTRIP OK: all {len(rebuilt)} files byte-for-byte identical (combined SHA-256: {digest[:16]}...)")
    return True


def main():
    p = argparse.ArgumentParser(description="NieR Replicant (PS3) loc-kit adapter")
    sub = p.add_subparsers(dest="cmd", required=True)

    pe = sub.add_parser("export", help="Export PS3 Japanese texts to source.jsonl")
    pe.add_argument("--ps3-dir", type=Path, default=PS3_EXTRACTED)
    pe.add_argument("--out", type=Path, default=SOURCE_JSONL)

    pi = sub.add_parser("import", help="Rebuild PS3 text files from translation/")
    pi.add_argument("--ps3-dir", type=Path, default=PS3_EXTRACTED)
    pi.add_argument("--out-dir", type=Path, required=True)
    pi.add_argument("--pseudo", action="store_true", help="Generate pseudolocalization")

    pr = sub.add_parser("roundtrip", help="Verify byte-for-byte identical export -> import")
    pr.add_argument("--ps3-dir", type=Path, default=PS3_EXTRACTED)

    pp = sub.add_parser("patch-sdat", help="Patch built texts into STABLE.SDAT")
    pp.add_argument("--ps3-dir", type=Path, default=PS3_EXTRACTED)
    pp.add_argument("--sdat", type=Path, default=PS3_SDAT_DEFAULT)
    pp.add_argument("--out", type=Path, required=True)
    pp.add_argument("--pseudo", action="store_true", help="Patch pseudolocalized texts")
    pp.add_argument("--use-western-font", action="store_true",
                    help="Swap FONT_MAIN_JP/FONT_VRAM_JP with compact Western FONT_MAIN/FONT_VRAM")

    args = p.parse_args()
    if args.cmd == "export":
        n = export_source(args.ps3_dir, args.out)
        print(f"Exported {n} entries to {args.out}")
    elif args.cmd == "import":
        tr = {} if args.pseudo else load_translations(TRANSLATION_DIR)
        built = build_ps3_files(args.ps3_dir, translations=tr, pseudo=args.pseudo)
        for rel, data in built.items():
            dst = args.out_dir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(data)
        print(f"Wrote {len(built)} files to {args.out_dir} (pseudo={args.pseudo})")
    elif args.cmd == "roundtrip":
        ok = verify_roundtrip(args.ps3_dir)
        sys.exit(0 if ok else 1)
    elif args.cmd == "patch-sdat":
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from cpk import patch_cpk_in_sdat

        tr = {} if args.pseudo else load_translations(TRANSLATION_DIR)
        built = build_ps3_files(args.ps3_dir, translations=tr, pseudo=args.pseudo)
        if args.use_western_font:
            built["FONT/FONT_MAIN_JP.PS3.BIN"] = (args.ps3_dir / "FONT/FONT_MAIN.PS3.BIN").read_bytes()
            built["FONT/FONT_VRAM_JP.PS3.BIN"] = (args.ps3_dir / "FONT/FONT_VRAM.PS3.BIN").read_bytes()
        stats = patch_cpk_in_sdat(args.sdat, args.out, built)
        print(f"Patched SDAT -> {args.out}: {stats}")


if __name__ == "__main__":
    main()
