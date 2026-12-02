#!/usr/bin/env python3
"""Read, inspect, and extract files from Criware CPK archives (including inside PS3 SDAT)."""
import argparse
import struct
import sys
from collections import Counter
from pathlib import Path

from sdat import SdatReader, patch_sdat_in_iso, patch_sdat_ranges

# @UTF column storage/type flags
FLAG_MASK = 0xF0
TYPE_MASK = 0x0F
FLAG_NAME = 0x10
FLAG_DEFAULT = 0x30
FLAG_ROW = 0x50

TYPE_U8 = 0
TYPE_S8 = 1
TYPE_U16 = 2
TYPE_S16 = 3
TYPE_U32 = 4
TYPE_S32 = 5
TYPE_U64 = 6
TYPE_S64 = 7
TYPE_F32 = 8
TYPE_F64 = 9
TYPE_STRING = 10
TYPE_DATA = 11

TYPE_STRUCT = {
    TYPE_U8: (">B", 1),
    TYPE_S8: (">b", 1),
    TYPE_U16: (">H", 2),
    TYPE_S16: (">h", 2),
    TYPE_U32: (">I", 4),
    TYPE_S32: (">i", 4),
    TYPE_U64: (">Q", 8),
    TYPE_S64: (">q", 8),
    TYPE_F32: (">f", 4),
    TYPE_F64: (">d", 8),
}


def decrypt_utf(data: bytes) -> bytes:
    """Undo Criware @UTF XOR obfuscation if present."""
    if data[:4] == b"@UTF":
        return data
    out = bytearray(data)
    m = 0x0000655F
    t = 0x00004115
    for i in range(len(out)):
        out[i] ^= (m & 0xFF)
        m = (m * t) & 0xFFFFFFFF
    if bytes(out[:4]) != b"@UTF":
        raise ValueError(f"Invalid @UTF magic after XOR: {bytes(out[:4])!r}")
    return bytes(out)


def parse_utf(raw: bytes) -> tuple[list[dict], bytes]:
    """Parse a Criware @UTF table into a list of row dicts."""
    buf = decrypt_utf(raw)
    table_size, = struct.unpack_from(">I", buf, 4)
    # Header starts at offset 8; offsets inside @UTF are relative to offset 8
    rows_off, strings_off, data_off, table_name_off, col_count, row_len, row_count = struct.unpack_from(
        ">IIIIHHI", buf, 8
    )
    rows_off += 8
    strings_off += 8
    data_off += 8

    def read_cstr(rel_off: int) -> str:
        pos = strings_off + rel_off
        end = buf.index(b"\x00", pos)
        return buf[pos:end].decode("utf-8", errors="replace")

    def read_val(vtype: int, pos: int) -> tuple[object, int]:
        if vtype in TYPE_STRUCT:
            fmt, sz = TYPE_STRUCT[vtype]
            return struct.unpack_from(fmt, buf, pos)[0], pos + sz
        if vtype == TYPE_STRING:
            rel, = struct.unpack_from(">I", buf, pos)
            return read_cstr(rel), pos + 4
        if vtype == TYPE_DATA:
            rel, sz = struct.unpack_from(">II", buf, pos)
            return buf[data_off + rel : data_off + rel + sz], pos + 8
        raise ValueError(f"Unknown @UTF type {vtype}")

    cols = []
    pos = 8 + 24  # 0x20
    for _ in range(col_count):
        flags = buf[pos]
        pos += 1
        storage = flags & FLAG_MASK
        vtype = flags & TYPE_MASK
        name = ""
        if storage & FLAG_NAME:
            name_rel, = struct.unpack_from(">I", buf, pos)
            pos += 4
            name = read_cstr(name_rel)
        default_val = None
        if (storage & 0x20) and not (storage & 0x40):
            # Constant column (0x30 or 0x20)
            default_val, pos = read_val(vtype, pos)
        cols.append((name, storage, vtype, default_val))

    rows = []
    for r in range(row_count):
        rpos = rows_off + r * row_len
        row = {}
        for name, storage, vtype, default_val in cols:
            if storage & 0x40:
                val, rpos = read_val(vtype, rpos)
            elif storage & 0x20:
                val = default_val
            else:
                val = None
            row[name] = val
        rows.append(row)
    return rows, buf


def decompress_crilayla(data: bytes) -> bytes:
    """Decompress a CRILAYLA-compressed CPK entry."""
    if data[:8] != b"CRILAYLA":
        return data
    uncomp_size, comp_size = struct.unpack_from("<II", data, 8)
    raw_prefix = data[16 + comp_size : 16 + comp_size + 0x100]
    out = bytearray(0x100 + uncomp_size)
    out[:0x100] = raw_prefix

    # Bit reader runs backwards from end of compressed stream
    src_end = 16 + comp_size
    bit_pos = 0
    bit_pool = 0
    src_idx = src_end

    def get_bits(n: int) -> int:
        nonlocal bit_pos, bit_pool, src_idx
        res = 0
        while n > 0:
            if bit_pos == 0:
                src_idx -= 1
                bit_pool = data[src_idx]
                bit_pos = 8
            take = min(n, bit_pos)
            bit_pos -= take
            res = (res << take) | ((bit_pool >> bit_pos) & ((1 << take) - 1))
            n -= take
        return res

    written = 0
    out_end = 0x100 + uncomp_size
    vle_lens = (2, 3, 5, 8)
    while written < uncomp_size:
        if get_bits(1) == 1:
            back_off = get_bits(13) + 3
            length = 3
            vle_level = 0
            while True:
                bits = vle_lens[vle_level] if vle_level < len(vle_lens) else 8
                this_val = get_bits(bits)
                length += this_val
                if this_val != (1 << bits) - 1:
                    break
                vle_level += 1
            for _ in range(length):
                dst = out_end - 1 - written
                out[dst] = out[dst + back_off]
                written += 1
        else:
            out[out_end - 1 - written] = get_bits(8)
            written += 1
    return bytes(out)


class CpkArchive:
    def __init__(self, reader):
        """`reader` must provide .read(offset, size) -> bytes."""
        self.reader = reader
        hdr_chunk = reader.read(0, 16)
        magic, unk, utf_size = struct.unpack("<4sIQ", hdr_chunk)
        if magic != b"CPK ":
            raise ValueError(f"Expected CPK magic, got {magic!r}")
        hdr_rows, _ = parse_utf(reader.read(16, utf_size))
        self.header = hdr_rows[0]
        self.toc_offset = self.header.get("TocOffset", 0) or 0
        self.toc_size = self.header.get("TocSize", 0) or 0
        self.content_offset = self.header.get("ContentOffset", 0) or 0
        self.align = self.header.get("Align", 2048) or 2048
        self.entries = []
        if self.toc_offset and self.toc_size:
            toc_hdr = reader.read(self.toc_offset, 16)
            tmagic, tunk, tsize = struct.unpack("<4sIQ", toc_hdr)
            if tmagic != b"TOC ":
                raise ValueError(f"Expected TOC magic at {self.toc_offset:#x}, got {tmagic!r}")
            toc_rows, _ = parse_utf(reader.read(self.toc_offset + 16, tsize))
            base = min(self.toc_offset, self.content_offset) if self.content_offset else self.toc_offset
            for r in toc_rows:
                d = (r.get("DirName") or "").strip("/")
                f = r.get("FileName") or ""
                path = f"{d}/{f}" if d else f
                self.entries.append({
                    "id": r.get("ID"),
                    "path": path,
                    "offset": base + r["FileOffset"],
                    "file_offset_rel": r["FileOffset"],
                    "file_size": r["FileSize"],
                    "extract_size": r["ExtractSize"],
                    "user_string": r.get("UserString"),
                })

    def read_entry(self, entry: dict, decompress: bool = True) -> bytes:
        raw = self.reader.read(entry["offset"], entry["file_size"])
        if decompress and raw[:8] == b"CRILAYLA":
            return decompress_crilayla(raw)
        return raw


def _utf_column_offsets(buf: bytes) -> tuple[int, int, dict[str, tuple[int, int]]]:
    """Return (rows_off, row_len, {col_name: (rel_offset_in_row, vtype)}) for row columns."""
    rows_off, strings_off, _data_off, _tname_off, col_cnt, row_len, _row_cnt = struct.unpack_from(
        ">IIIIHHI", buf, 8
    )
    rows_off += 8
    strings_off += 8
    pos = 32
    r_off = 0
    cols = {}
    for _ in range(col_cnt):
        flags = buf[pos]
        pos += 1
        st = flags & FLAG_MASK
        vt = flags & TYPE_MASK
        name = ""
        if st & FLAG_NAME:
            nr, = struct.unpack_from(">I", buf, pos)
            pos += 4
            spos = strings_off + nr
            name = buf[spos : buf.index(b"\x00", spos)].decode("utf-8", errors="replace")
        sz = TYPE_STRUCT[vt][1] if vt in TYPE_STRUCT else (4 if vt == TYPE_STRING else 8)
        if (st & 0x20) and not (st & 0x40):
            pos += sz
        elif st & 0x40:
            cols[name] = (r_off, vt)
            r_off += sz
    return rows_off, row_len, cols


def _align_up(size: int, align: int) -> int:
    return ((size + align - 1) // align) * align


def _find_local_pack_window(
    sorted_entries: list[tuple[int, dict]],
    pos_idx: int,
    new_sizes: dict[int, int],
    align: int,
    max_window: int = 32,
) -> tuple[int, int] | None:
    """Find the smallest contiguous window [lo..hi] containing pos_idx whose updated aligned
    sizes fit within the original contiguous byte span of [lo..hi]."""
    n = len(sorted_entries)
    best: tuple[int, int, int] | None = None  # (span_bytes, lo, hi)
    for lo in range(max(0, pos_idx - max_window), pos_idx + 1):
        start_off = sorted_entries[lo][1]["offset"]
        need_bytes = 0
        for hi in range(lo, min(n, lo + max_window + 1)):
            ridx, e = sorted_entries[hi]
            cur_end = e["offset"] + _align_up(e["file_size"], align)
            if hi > lo:
                prev_e = sorted_entries[hi - 1][1]
                prev_end = prev_e["offset"] + _align_up(prev_e["file_size"], align)
                if e["offset"] < prev_end:
                    break  # overlapping entries (unexpected)
            sz = new_sizes.get(ridx, e["file_size"])
            need_bytes += _align_up(sz, align)
            if hi >= pos_idx:
                avail_bytes = cur_end - start_off
                if need_bytes <= avail_bytes:
                    cand = (avail_bytes, lo, hi)
                    if best is None or cand[0] < best[0]:
                        best = cand
                    break
    return (best[1], best[2]) if best else None


def _compute_cpk_patches(
    orig_path: Path,
    replacements: dict[str, bytes],
    base_offset: int = 0,
) -> tuple[list[tuple[int, bytes]], int, dict]:
    with SdatReader(orig_path, base_offset=base_offset) as sr:
        cpk = CpkArchive(sr)
        align = cpk.align
        base = min(cpk.toc_offset, cpk.content_offset) if cpk.content_offset else cpk.toc_offset

        _, _, hdr_utf_sz = struct.unpack("<4sIQ", sr.read(0, 16))
        hdr_raw = sr.read(16, hdr_utf_sz)
        hdr_obf = hdr_raw[:4] != b"@UTF"
        hdr_buf = bytearray(decrypt_utf(hdr_raw))
        hdr_rows_off, _hdr_rlen, hdr_cols = _utf_column_offsets(bytes(hdr_buf))

        _, _, toc_utf_sz = struct.unpack("<4sIQ", sr.read(cpk.toc_offset, 16))
        toc_raw = sr.read(cpk.toc_offset + 16, toc_utf_sz)
        toc_obf = toc_raw[:4] != b"@UTF"
        toc_buf = bytearray(decrypt_utf(toc_raw))
        toc_rows_off, toc_rlen, toc_cols = _utf_column_offsets(bytes(toc_buf))

        by_path = {e["path"].upper(): (idx, e) for idx, e in enumerate(cpk.entries)}

        etoc_off = cpk.header.get("EtocOffset") or 0
        orig_file_size = sr.header.file_size
        etoc_bytes = sr.read(etoc_off, orig_file_size - etoc_off) if etoc_off else b""

        # Filter to entries that actually changed
        changed: dict[int, bytes] = {}
        unchanged = 0
        for path_key, new_data in replacements.items():
            key_u = path_key.upper()
            if key_u not in by_path:
                raise KeyError(f"CPK entry not found: {path_key}")
            row_idx, entry = by_path[key_u]
            orig_data = sr.read(entry["offset"], entry["file_size"])
            if new_data == orig_data:
                unchanged += 1
            else:
                changed[row_idx] = new_data

        # First try local contiguous window packing for any entry exceeding its original slot
        sorted_entries = sorted(enumerate(cpk.entries), key=lambda pair: pair[1]["offset"])
        pos_by_row = {ridx: pos for pos, (ridx, _) in enumerate(sorted_entries)}
        new_sizes = {ridx: len(data) for ridx, data in changed.items()}
        packed_windows: list[tuple[int, int]] = []
        packed_rows: set[int] = set()

        for ridx, new_data in changed.items():
            if ridx in packed_rows:
                continue
            entry = cpk.entries[ridx]
            if len(new_data) > _align_up(entry["file_size"], align):
                win = _find_local_pack_window(sorted_entries, pos_by_row[ridx], new_sizes, align)
                if win is not None:
                    lo, hi = win
                    if not any(sorted_entries[k][0] in packed_rows for k in range(lo, hi + 1)):
                        packed_windows.append((lo, hi))
                        for k in range(lo, hi + 1):
                            packed_rows.add(sorted_entries[k][0])

        patches: list[tuple[int, bytes]] = []
        append_cursor = _align_up(etoc_off if etoc_off else orig_file_size, align)
        relocated = 0
        in_place = 0

        # Apply local packed windows (preserves exact SDAT size!)
        for lo, hi in packed_windows:
            start_off = sorted_entries[lo][1]["offset"]
            end_off = sorted_entries[hi][1]["offset"] + _align_up(sorted_entries[hi][1]["file_size"], align)
            cursor = start_off
            win_buf = bytearray()
            for k in range(lo, hi + 1):
                ridx, entry = sorted_entries[k]
                if ridx in changed:
                    data = changed[ridx]
                    in_place += 1
                else:
                    data = sr.read(entry["offset"], entry["file_size"])
                slot = _align_up(len(data), align)
                win_buf.extend(data)
                win_buf.extend(b"\x00" * (slot - len(data)))
                row_pos = toc_rows_off + ridx * toc_rlen
                struct.pack_into(">I", toc_buf, row_pos + toc_cols["FileSize"][0], len(data))
                struct.pack_into(">I", toc_buf, row_pos + toc_cols["ExtractSize"][0], len(data))
                struct.pack_into(">Q", toc_buf, row_pos + toc_cols["FileOffset"][0], cursor - base)
                cursor += slot
            if cursor < end_off:
                win_buf.extend(b"\x00" * (end_off - cursor))
            patches.append((start_off, bytes(win_buf)))

        # Apply remaining changed entries
        for ridx, new_data in changed.items():
            if ridx in packed_rows:
                continue
            entry = cpk.entries[ridx]
            new_sz = len(new_data)
            orig_slot = _align_up(entry["file_size"], align)
            if new_sz <= orig_slot:
                padded = new_data + b"\x00" * (orig_slot - new_sz)
                new_off = entry["offset"]
                patches.append((new_off, padded))
                in_place += 1
            else:
                new_slot = _align_up(new_sz, align)
                padded = new_data + b"\x00" * (new_slot - new_sz)
                new_off = append_cursor
                patches.append((new_off, padded))
                append_cursor += new_slot
                relocated += 1

            row_pos = toc_rows_off + ridx * toc_rlen
            struct.pack_into(">I", toc_buf, row_pos + toc_cols["FileSize"][0], new_sz)
            struct.pack_into(">I", toc_buf, row_pos + toc_cols["ExtractSize"][0], new_sz)
            struct.pack_into(">Q", toc_buf, row_pos + toc_cols["FileOffset"][0], new_off - base)

        new_total_size = orig_file_size
        if relocated > 0:
            new_etoc_off = append_cursor
            if etoc_bytes:
                patches.append((new_etoc_off, etoc_bytes))
                new_total_size = new_etoc_off + len(etoc_bytes)
            else:
                new_total_size = new_etoc_off
            new_content_size = new_etoc_off - cpk.content_offset
            struct.pack_into(">Q", hdr_buf, hdr_rows_off + hdr_cols["ContentSize"][0], new_content_size)
            if "EtocOffset" in hdr_cols and etoc_off:
                struct.pack_into(">Q", hdr_buf, hdr_rows_off + hdr_cols["EtocOffset"][0], new_etoc_off)
            new_hdr = decrypt_utf(bytes(hdr_buf)) if hdr_obf else bytes(hdr_buf)
            patches.append((16, new_hdr))

        if in_place > 0 or relocated > 0:
            new_toc = decrypt_utf(bytes(toc_buf)) if toc_obf else bytes(toc_buf)
            patches.append((cpk.toc_offset + 16, new_toc))

    return patches, new_total_size, {"in_place": in_place, "relocated": relocated, "unchanged": unchanged}


def patch_cpk_in_sdat(
    orig_sdat: Path,
    out_sdat: Path,
    replacements: dict[str, bytes],
    progress=None,
) -> dict:
    """Patch one or more CPK files inside a standalone PS3 SDAT container."""
    patches, new_total_size, cpk_stats = _compute_cpk_patches(orig_sdat, replacements, base_offset=0)
    sdat_stats = patch_sdat_ranges(orig_sdat, out_sdat, patches, new_file_size=new_total_size, progress=progress)
    return {**cpk_stats, **sdat_stats}


def patch_cpk_in_iso(
    orig_iso: Path,
    out_iso: Path,
    sdat_offset: int,
    sdat_size: int,
    replacements: dict[str, bytes],
    progress=None,
) -> dict:
    """Patch one or more CPK files inside STABLE.SDAT embedded in a decrypted PS3 ISO."""
    patches, new_total_size, cpk_stats = _compute_cpk_patches(orig_iso, replacements, base_offset=sdat_offset)
    sdat_stats = patch_sdat_in_iso(
        orig_iso,
        out_iso,
        sdat_offset,
        sdat_size,
        patches,
        new_file_size=new_total_size,
        progress=progress,
    )
    return {**cpk_stats, **sdat_stats}


def main():
    p = argparse.ArgumentParser(description="Inspect and extract Criware CPK inside PS3 SDAT")
    p.add_argument("sdat", type=Path)
    p.add_argument("--list", action="store_true")
    p.add_argument("--filter", help="Substring filter for paths")
    p.add_argument("--extract-dir", type=Path, help="Extract matching files to directory")
    args = p.parse_args()

    with SdatReader(args.sdat) as sr:
        cpk = CpkArchive(sr)
        print(f"CPK header keys: { {k: v for k, v in cpk.header.items() if not isinstance(v, (bytes, bytearray))} }")
        print(f"Total TOC entries: {len(cpk.entries)}")
        dirs = Counter("/".join(e["path"].split("/")[:2]) for e in cpk.entries)
        print("Top 2-level dirs:", dirs.most_common(30))
        exts = Counter(Path(e["path"]).suffix.lower() for e in cpk.entries)
        print("Extensions:", exts.most_common(20))

        matches = cpk.entries
        if args.filter:
            fl = args.filter.lower()
            matches = [e for e in matches if fl in e["path"].lower()]
            print(f"Matching '{args.filter}': {len(matches)}")

        if args.list:
            for e in matches[:120]:
                comp = "CRILAYLA" if e["file_size"] != e["extract_size"] else "RAW"
                print(f"  [{e['id']:5}] off={e['offset']:#011x} sz={e['file_size']:8} ext={e['extract_size']:8} {comp:8} {e['path']}")

        if args.extract_dir:
            for e in matches:
                out = args.extract_dir / e["path"]
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(cpk.read_entry(e, decompress=True))
            print(f"Extracted {len(matches)} files to {args.extract_dir}")


if __name__ == "__main__":
    main()
