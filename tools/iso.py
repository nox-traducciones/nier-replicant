#!/usr/bin/env python3
"""Minimal pure-Python ISO 9660 (Level 3 multi-extent) locator for PS3 decrypted ISOs.

Locates PS3_GAME/USRDIR/MEDIA/STABLE.SDAT inside a decrypted PlayStation 3 ISO
(Redump decrypted / PS3Dec / makeps3iso / GenPS3ISO) without external libraries.
"""
import struct
from pathlib import Path

SECTOR_SIZE = 2048


def _parse_dir_records(buf: bytes, joliet: bool = False) -> list[dict]:
    """Parse ISO 9660 directory records, merging consecutive multi-extent records (>4 GiB)."""
    entries: list[dict] = []
    pos = 0
    n = len(buf)
    pending: dict | None = None

    while pos < n:
        rec_len = buf[pos]
        if rec_len == 0:
            # Pad to next 2048-byte sector boundary
            next_sec = ((pos // SECTOR_SIZE) + 1) * SECTOR_SIZE
            if next_sec <= pos:
                break
            pos = next_sec
            continue
        if pos + rec_len > n or rec_len < 34:
            break
        ext_lba = struct.unpack_from("<I", buf, pos + 2)[0]
        data_len = struct.unpack_from("<I", buf, pos + 10)[0]
        flags = buf[pos + 25]
        id_len = buf[pos + 32]
        raw_id = buf[pos + 33 : pos + 33 + id_len]
        pos += rec_len

        if raw_id in (b"\x00", b"\x01"):
            continue
        if joliet:
            name = raw_id.decode("utf-16-be", errors="replace")
        else:
            name = raw_id.decode("latin-1")
        if ";" in name:
            name = name.split(";", 1)[0]
        name = name.rstrip(".")
        is_dir = bool(flags & 0x02)
        multi = bool(flags & 0x80)

        if pending is not None and pending["name"].upper() == name.upper():
            pending["extents"].append((ext_lba, data_len))
            pending["size"] += data_len
            if not multi:
                entries.append(pending)
                pending = None
        elif multi:
            pending = {
                "name": name,
                "is_dir": is_dir,
                "extents": [(ext_lba, data_len)],
                "size": data_len,
            }
        else:
            if pending is not None:
                entries.append(pending)
                pending = None
            entries.append({
                "name": name,
                "is_dir": is_dir,
                "extents": [(ext_lba, data_len)],
                "size": data_len,
            })

    if pending is not None:
        entries.append(pending)
    return entries


def _read_dir_chain(f, extents: list[tuple[int, int]], blk_size: int) -> bytes:
    chunks = []
    for lba, sz in extents:
        f.seek(lba * blk_size)
        chunks.append(f.read(sz))
    return b"".join(chunks)


def _walk_iso_path(f, root_ext: tuple[int, int], blk_size: int, parts: tuple[str, ...], joliet: bool) -> dict | None:
    cur_extents = [root_ext]
    for i, target in enumerate(parts):
        raw = _read_dir_chain(f, cur_extents, blk_size)
        records = _parse_dir_records(raw, joliet=joliet)
        match = next((r for r in records if r["name"].upper() == target.upper()), None)
        if match is None:
            return None
        if i == len(parts) - 1:
            return match
        if not match["is_dir"]:
            return None
        cur_extents = match["extents"]
    return None


def find_sdat_in_iso(iso_path: Path, target_parts: tuple[str, ...] = ("PS3_GAME", "USRDIR", "MEDIA", "STABLE.SDAT")) -> tuple[int, int]:
    """Return `(byte_offset, total_byte_size)` of `PS3_GAME/USRDIR/MEDIA/STABLE.SDAT` inside a decrypted PS3 ISO.

    Raises ValueError with a clear Spanish message if the ISO is encrypted, invalid, or not NieR Replicant.
    """
    iso_size = iso_path.stat().st_size
    if iso_size < 0x9000:
        raise ValueError(f"El archivo es demasiado pequeño para ser una imagen .iso de PS3 ({iso_path.name}).")

    with iso_path.open("rb") as f:
        # Scan Volume Descriptors starting at sector 16 (0x8000)
        pvd_root = None
        svd_root = None
        blk_size = SECTOR_SIZE
        for sec in range(16, 48):
            f.seek(sec * SECTOR_SIZE)
            vd = f.read(SECTOR_SIZE)
            if len(vd) < SECTOR_SIZE or vd[1:6] != b"CD001":
                break
            vtype = vd[0]
            if vtype == 255:
                break
            if vtype == 1 and pvd_root is None:
                blk_size = struct.unpack_from("<H", vd, 128)[0] or SECTOR_SIZE
                root_lba = struct.unpack_from("<I", vd, 156 + 2)[0]
                root_sz = struct.unpack_from("<I", vd, 156 + 10)[0]
                pvd_root = (root_lba, root_sz)
            elif vtype == 2 and svd_root is None:
                esc = vd[88:91]
                if esc in (b"%/@", b"%/C", b"%/E"):
                    root_lba = struct.unpack_from("<I", vd, 156 + 2)[0]
                    root_sz = struct.unpack_from("<I", vd, 156 + 10)[0]
                    svd_root = (root_lba, root_sz)

        if pvd_root is None and svd_root is None:
            raise ValueError(
                "No se encontró un sistema de archivos ISO 9660 válido en esta imagen .iso. "
                "Asegúrate de usar una imagen .iso descifrada de NieR Replicant para PS3 (BLJM60223)."
            )

        entry = None
        if pvd_root is not None:
            entry = _walk_iso_path(f, pvd_root, blk_size, target_parts, joliet=False)
        if entry is None and svd_root is not None:
            entry = _walk_iso_path(f, svd_root, blk_size, target_parts, joliet=True)

        if entry is None or entry["is_dir"]:
            raise ValueError(
                "No encontré PS3_GAME/USRDIR/MEDIA/STABLE.SDAT dentro de este .iso. "
                "Asegúrate de que sea NieR Replicant para PS3 (BLJM60223)."
            )

        extents = entry["extents"]
        # Verify multi-extent contiguity on disc
        for prev, curr in zip(extents, extents[1:]):
            prev_lba, prev_sz = prev
            expected_lba = prev_lba + (prev_sz + blk_size - 1) // blk_size
            if curr[0] != expected_lba:
                raise ValueError(
                    "STABLE.SDAT está fragmentado en el .iso (extents no contiguos). "
                    "Descomprime el .iso en una carpeta y arrastra la carpeta al instalador."
                )

        sdat_offset = extents[0][0] * blk_size
        sdat_size = entry["size"]
        if sdat_offset + sdat_size > iso_size:
            raise ValueError("El archivo .iso parece incompleto o truncado (STABLE.SDAT excede el tamaño del .iso).")

        # Verify decrypted SDAT header magic ("NPD\x00")
        f.seek(sdat_offset)
        magic = f.read(4)
        if magic != b"NPD\x00":
            raise ValueError(
                "Este .iso todavía está cifrado (la cabecera de STABLE.SDAT no es legible). "
                "Descífralo primero (por ejemplo con PS3Dec) para obtener un .iso descifrado y vuelve a intentarlo."
            )

        return sdat_offset, sdat_size
