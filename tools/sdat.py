#!/usr/bin/env python3
"""Decrypt, inspect, and re-encrypt PS3 SDAT v2 containers (flags 0x0100000c).

Used for NieR Replicant (PS3, BLJM60223) PS3_GAME/USRDIR/MEDIA/STABLE.SDAT.
Uses hardware-accelerated AES-128 via `cryptography` and 64-bit offsets (>4 GiB safe).
"""
import argparse
import struct
import sys
from pathlib import Path

from cryptography.hazmat.primitives import cmac
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

SDAT_KEY = bytes.fromhex("0d655ef8e674a98ab8505cfa7d012933")
EDAT_KEY_0 = bytes.fromhex("be959ca8308defa2e5e180c63712a9ae")
EDAT_IV = b"\x00" * 16

SDAT_FLAG = 0x01000000
EDAT_COMPRESSED_FLAG = 0x00000001
EDAT_FLAG_0x02 = 0x00000002
EDAT_ENCRYPTED_KEY_FLAG = 0x00000008
EDAT_FLAG_0x10 = 0x00000010
EDAT_FLAG_0x20 = 0x00000020


def _xor16(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))


def _aes_ecb_encrypt(key: bytes, data: bytes) -> bytes:
    enc = Cipher(algorithms.AES(key), modes.ECB()).encryptor()
    return enc.update(data) + enc.finalize()


def _aes_cbc_decrypt(key: bytes, iv: bytes, data: bytes) -> bytes:
    dec = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
    return dec.update(data) + dec.finalize()


def _aes_cbc_encrypt(key: bytes, iv: bytes, data: bytes) -> bytes:
    enc = Cipher(algorithms.AES(key), modes.CBC(iv)).encryptor()
    return enc.update(data) + enc.finalize()


def _aes_cmac(key: bytes, data: bytes) -> bytes:
    c = cmac.CMAC(algorithms.AES(key))
    c.update(data)
    return c.finalize()


class SdatHeader:
    def __init__(self, raw: bytes):
        if len(raw) < 0x100 or raw[:4] != b"NPD\x00":
            raise ValueError("Not a valid NPD/SDAT header")
        self.raw = bytearray(raw[:0x100])
        self.npd_version, self.license, self.app_type = struct.unpack_from(">III", raw, 4)
        self.content_id = raw[0x10:0x40]
        self.digest = raw[0x40:0x50]
        self.title_hash = raw[0x50:0x60]
        self.dev_hash = raw[0x60:0x70]
        self.flags, self.block_size, self.file_size = struct.unpack_from(">IIQ", raw, 0x80)
        self.metadata_hash = raw[0x90:0xA0]
        self.header_hash = raw[0xA0:0xB0]
        if not (self.flags & SDAT_FLAG):
            raise ValueError(f"Expected SDAT flag, got {self.flags:#010x}")
        if self.flags & (EDAT_COMPRESSED_FLAG | EDAT_FLAG_0x10 | EDAT_FLAG_0x20 | EDAT_FLAG_0x02):
            raise ValueError(f"Unsupported SDAT flags: {self.flags:#010x}")
        self.crypt_key = _xor16(self.dev_hash, SDAT_KEY)
        self.encrypted_keys = bool(self.flags & EDAT_ENCRYPTED_KEY_FLAG)
        self.header_cmac_key = (
            _aes_cbc_decrypt(EDAT_KEY_0, EDAT_IV, self.crypt_key)
            if self.encrypted_keys
            else self.crypt_key
        )
        self.iv = b"\x00" * 16 if self.npd_version <= 1 else self.digest
        self.block_num = (self.file_size + self.block_size - 1) // self.block_size
        self.metadata_offset = 0x100
        self.data_offset = self.metadata_offset + self.block_num * 0x10
        self._ecb_crypt = Cipher(algorithms.AES(self.crypt_key), modes.ECB())
        self._cbc_edat0 = Cipher(algorithms.AES(EDAT_KEY_0), modes.CBC(EDAT_IV))

    def block_key(self, block_idx: int) -> bytes:
        src = (b"\x00" * 12) if self.npd_version <= 1 else self.dev_hash[:12]
        b_key = src + struct.pack(">I", block_idx)
        enc = self._ecb_crypt.encryptor()
        key_res = enc.update(b_key) + enc.finalize()
        if self.encrypted_keys:
            dec = self._cbc_edat0.decryptor()
            return dec.update(key_res) + dec.finalize()
        return key_res


class SdatReader:
    """Random-access reader over an encrypted PS3 SDAT file (standalone or inside an ISO)."""

    def __init__(self, path: str | Path, base_offset: int = 0):
        self.path = Path(path)
        self.base_offset = base_offset
        self._f = self.path.open("rb")
        self._f.seek(base_offset)
        self.header = SdatHeader(self._f.read(0x100))

    def close(self):
        self._f.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def verify_header(self) -> tuple[bool, bool]:
        """Verify header CMAC (0xA0) and metadata table CMAC (0x90)."""
        hdr_ok = _aes_cmac(self.header.header_cmac_key, bytes(self.header.raw[:0xA0])) == self.header.header_hash
        self._f.seek(self.base_offset + self.header.metadata_offset)
        meta = self._f.read(self.header.block_num * 0x10)
        meta_ok = _aes_cmac(self.header.header_cmac_key, meta) == self.header.metadata_hash
        return hdr_ok, meta_ok

    def read_block(self, block_idx: int, verify: bool = False) -> bytes:
        h = self.header
        if block_idx < 0 or block_idx >= h.block_num:
            raise IndexError(f"Block {block_idx} out of range (0..{h.block_num - 1})")
        if block_idx == h.block_num - 1 and (h.file_size % h.block_size):
            plain_len = h.file_size % h.block_size
        else:
            plain_len = h.block_size
        enc_len = (plain_len + 0xF) & ~0xF
        off = self.base_offset + h.data_offset + block_idx * h.block_size
        self._f.seek(off)
        enc = self._f.read(enc_len)
        bkey = h.block_key(block_idx)
        if verify:
            self._f.seek(self.base_offset + h.metadata_offset + block_idx * 0x10)
            expected = self._f.read(0x10)
            actual = _aes_cmac(bkey, enc)
            if actual != expected:
                raise ValueError(f"CMAC mismatch at block {block_idx}: {actual.hex()} != {expected.hex()}")
        dec = _aes_cbc_decrypt(bkey, h.iv, enc)
        return dec[:plain_len]

    def read(self, offset: int, size: int) -> bytes:
        h = self.header
        if offset < 0 or offset > h.file_size:
            raise ValueError(f"Offset {offset} out of range (0..{h.file_size})")
        size = min(size, h.file_size - offset)
        if size <= 0:
            return b""
        out = bytearray()
        pos = offset
        rem = size
        bs = h.block_size
        while rem > 0:
            blk_idx = pos // bs
            blk_off = pos % bs
            blk = self.read_block(blk_idx)
            take = min(rem, len(blk) - blk_off)
            out.extend(blk[blk_off : blk_off + take])
            pos += take
            rem -= take
        return bytes(out)


def decrypt_sdat(sdat_path: Path, out_path: Path, verify: bool = False) -> None:
    with SdatReader(sdat_path) as r:
        h = r.header
        hdr_ok, meta_ok = r.verify_header()
        if not (hdr_ok and meta_ok):
            raise ValueError(f"Header verification failed: hdr={hdr_ok}, meta={meta_ok}")
        r._f.seek(h.metadata_offset)
        all_meta = r._f.read(h.block_num * 0x10) if verify else None
        r._f.seek(h.data_offset)
        bs = h.block_size
        with out_path.open("wb") as out:
            for i in range(h.block_num):
                plain_len = (h.file_size % bs) if (i == h.block_num - 1 and h.file_size % bs) else bs
                enc_len = (plain_len + 0xF) & ~0xF
                enc = r._f.read(enc_len)
                bkey = h.block_key(i)
                if verify:
                    expected = all_meta[i * 0x10 : (i + 1) * 0x10]
                    if _aes_cmac(bkey, enc) != expected:
                        raise ValueError(f"Block {i} CMAC mismatch")
                dec = _aes_cbc_decrypt(bkey, h.iv, enc)
                out.write(dec[:plain_len])
                if (i + 1) % 25000 == 0 or i + 1 == h.block_num:
                    pct = 100.0 * (i + 1) / h.block_num
                    print(f"  decrypted {i + 1}/{h.block_num} blocks ({pct:.1f}%)", flush=True)


def encrypt_sdat(dat_path: Path, out_sdat_path: Path, template_sdat_path: Path) -> None:
    """Encrypt a decrypted DAT back to SDAT v2 using the original SDAT header template.

    If `dat_path` is byte-identical to the decrypted original (same size and content),
    the output SDAT is byte-for-byte identical to `template_sdat_path`.
    """
    with template_sdat_path.open("rb") as tf:
        orig_hdr_bytes = tf.read(0x100)
    new_size = dat_path.stat().st_size
    hdr_buf = bytearray(orig_hdr_bytes)
    struct.pack_into(">Q", hdr_buf, 0x88, new_size)
    h = SdatHeader(bytes(hdr_buf))
    bs = h.block_size
    meta = bytearray(h.block_num * 0x10)

    with dat_path.open("rb") as inp, out_sdat_path.open("wb") as out:
        # Reserve space for header + metadata table
        out.write(b"\x00" * h.data_offset)
        for i in range(h.block_num):
            plain_len = (new_size % bs) if (i == h.block_num - 1 and new_size % bs) else bs
            plain = inp.read(plain_len)
            if len(plain) != plain_len:
                raise IOError(f"Short read at block {i}")
            pad_len = (plain_len + 0xF) & ~0xF
            if pad_len != plain_len:
                plain = plain + b"\x00" * (pad_len - plain_len)
            bkey = h.block_key(i)
            enc = _aes_cbc_encrypt(bkey, h.iv, plain)
            out.write(enc)
            meta[i * 0x10 : (i + 1) * 0x10] = _aes_cmac(bkey, enc)
            if (i + 1) % 25000 == 0 or i + 1 == h.block_num:
                pct = 100.0 * (i + 1) / h.block_num
                print(f"  encrypted {i + 1}/{h.block_num} blocks ({pct:.1f}%)", flush=True)

        # Compute metadata hash (0x90) and header hash (0xA0)
        meta_hash = _aes_cmac(h.header_cmac_key, bytes(meta))
        hdr_buf[0x90:0xA0] = meta_hash
        hdr_hash = _aes_cmac(h.header_cmac_key, bytes(hdr_buf[:0xA0]))
        hdr_buf[0xA0:0xB0] = hdr_hash
        out.seek(0)
        out.write(hdr_buf)
        out.write(meta)


def _copy_raw_range(src_f, dst_f, start: int, length: int, on_bytes=None) -> None:
    src_f.seek(start)
    rem = length
    while rem > 0:
        chunk = src_f.read(min(rem, 4 * 1024 * 1024))
        if not chunk:
            raise IOError("Lectura incompleta al copiar datos del archivo")
        dst_f.write(chunk)
        rem -= len(chunk)
        if on_bytes:
            on_bytes(len(chunk))


def _write_patched_sdat_stream(
    r: SdatReader,
    out,
    out_base_offset: int,
    sdat_orig_total: int,
    patches: list[tuple[int, bytes]],
    new_file_size: int | None = None,
    on_bytes=None,
) -> dict:
    oh = r.header
    bs = oh.block_size
    final_size = oh.file_size if new_file_size is None else new_file_size
    hdr_buf = bytearray(oh.raw)
    struct.pack_into(">Q", hdr_buf, 0x88, final_size)
    nh = SdatHeader(bytes(hdr_buf))

    # Index patches per 16 KiB block
    blk_patches: dict[int, list[tuple[int, bytes]]] = {}
    for off, data in patches:
        if not data:
            continue
        pos = off
        end = off + len(data)
        dpos = 0
        while pos < end:
            bidx = pos // bs
            boff = pos % bs
            take = min(bs - boff, end - pos)
            blk_patches.setdefault(bidx, []).append((boff, data[dpos : dpos + take]))
            pos += take
            dpos += take

    if final_size != oh.file_size:
        if oh.block_num > 0:
            blk_patches.setdefault(oh.block_num - 1, [])
        if nh.block_num > 0:
            blk_patches.setdefault(nh.block_num - 1, [])
        for bidx in range(oh.block_num, nh.block_num):
            blk_patches.setdefault(bidx, [])

    r._f.seek(r.base_offset + oh.metadata_offset)
    orig_meta = r._f.read(oh.block_num * 0x10)
    new_meta = bytearray(nh.block_num * 0x10)
    copy_meta_blocks = min(oh.block_num, nh.block_num)
    new_meta[: copy_meta_blocks * 0x10] = orig_meta[: copy_meta_blocks * 0x10]

    reencrypted = 0
    out.seek(out_base_offset)
    out.write(b"\x00" * nh.data_offset)
    if on_bytes:
        on_bytes(nh.data_offset)

    i = 0
    while i < nh.block_num:
        if i not in blk_patches and i < oh.block_num:
            run_start = i
            while i < nh.block_num and i < oh.block_num and i not in blk_patches:
                if i == oh.block_num - 1 or i == nh.block_num - 1:
                    if i == run_start:
                        i += 1
                    break
                i += 1
            run_count = i - run_start
            if run_count == 1 and run_start == oh.block_num - 1 and run_start == nh.block_num - 1:
                plain_len = (oh.file_size % bs) or bs
                enc_len = (plain_len + 0xF) & ~0xF
                r._f.seek(r.base_offset + oh.data_offset + run_start * bs)
                raw_last = r._f.read(enc_len)
                out.write(raw_last)
                if on_bytes:
                    on_bytes(len(raw_last))
            else:
                _copy_raw_range(
                    r._f,
                    out,
                    r.base_offset + oh.data_offset + run_start * bs,
                    run_count * bs,
                    on_bytes=on_bytes,
                )
        else:
            plain_len = (final_size % bs) if (i == nh.block_num - 1 and final_size % bs) else bs
            buf = bytearray(plain_len)
            if i < oh.block_num:
                orig_blk = r.read_block(i, verify=False)
                take = min(len(orig_blk), plain_len)
                buf[:take] = orig_blk[:take]
            for boff, pdata in blk_patches.get(i, ()):
                buf[boff : boff + len(pdata)] = pdata
            pad_len = (plain_len + 0xF) & ~0xF
            if pad_len != plain_len:
                buf.extend(b"\x00" * (pad_len - plain_len))
            bkey = nh.block_key(i)
            enc = _aes_cbc_encrypt(bkey, nh.iv, bytes(buf))
            out.write(enc)
            if on_bytes:
                on_bytes(len(enc))
            new_meta[i * 0x10 : (i + 1) * 0x10] = _aes_cmac(bkey, enc)
            reencrypted += 1
            i += 1

    # Preserve any Sony SDAT footer/trailer bytes (e.g. b"SDATA 2.7.0.W\x00\x00\x00")
    orig_data_end = oh.data_offset + ((oh.file_size + 0xF) & ~0xF)
    if sdat_orig_total > orig_data_end:
        _copy_raw_range(
            r._f,
            out,
            r.base_offset + orig_data_end,
            sdat_orig_total - orig_data_end,
            on_bytes=on_bytes,
        )

    # Update header CMACs (0x90 metadata hash, 0xA0 header hash)
    meta_hash = _aes_cmac(nh.header_cmac_key, bytes(new_meta))
    hdr_buf[0x90:0xA0] = meta_hash
    hdr_hash = _aes_cmac(nh.header_cmac_key, bytes(hdr_buf[:0xA0]))
    hdr_buf[0xA0:0xB0] = hdr_hash
    end_pos = out.tell()
    out.seek(out_base_offset)
    out.write(hdr_buf)
    out.write(new_meta)
    out.seek(end_pos)

    return {
        "total_blocks": nh.block_num,
        "reencrypted_blocks": reencrypted,
        "orig_size": oh.file_size,
        "new_size": final_size,
    }


def patch_sdat_ranges(
    orig_sdat_path: Path,
    out_sdat_path: Path,
    patches: list[tuple[int, bytes]],
    new_file_size: int | None = None,
    progress=None,
) -> dict:
    """Create a patched SDAT copying untouched encrypted blocks raw and re-encrypting only modified blocks."""
    orig_total = orig_sdat_path.stat().st_size
    written = 0

    def on_bytes(n: int):
        nonlocal written
        written += n
        if progress:
            progress(min(written, orig_total), orig_total)

    with SdatReader(orig_sdat_path) as r:
        out_sdat_path.parent.mkdir(parents=True, exist_ok=True)
        with out_sdat_path.open("wb") as out:
            stats = _write_patched_sdat_stream(
                r, out, 0, orig_total, patches, new_file_size=new_file_size, on_bytes=on_bytes
            )
    if progress:
        progress(orig_total, orig_total)
    return stats


def patch_sdat_in_iso(
    orig_iso_path: Path,
    out_iso_path: Path,
    sdat_offset: int,
    sdat_size: int,
    patches: list[tuple[int, bytes]],
    new_file_size: int | None = None,
    progress=None,
) -> dict:
    """Create a patched PS3 decrypted ISO replacing STABLE.SDAT in-place at its exact LBA/size."""
    iso_total = orig_iso_path.stat().st_size
    written = 0

    def on_bytes(n: int):
        nonlocal written
        written += n
        if progress:
            progress(min(written, iso_total), iso_total)

    with SdatReader(orig_iso_path, base_offset=sdat_offset) as r:
        if new_file_size is not None and new_file_size != r.header.file_size:
            raise ValueError(
                f"El STABLE.SDAT parcheado cambió de tamaño ({r.header.file_size} -> {new_file_size}), "
                "no se puede incrustar sin reconstruir el sistema de archivos ISO."
            )
        out_iso_path.parent.mkdir(parents=True, exist_ok=True)
        with out_iso_path.open("wb") as out:
            if sdat_offset > 0:
                _copy_raw_range(r._f, out, 0, sdat_offset, on_bytes=on_bytes)
            stats = _write_patched_sdat_stream(
                r, out, sdat_offset, sdat_size, patches, new_file_size=r.header.file_size, on_bytes=on_bytes
            )
            tail_start = sdat_offset + sdat_size
            if out.tell() != tail_start:
                raise IOError(
                    f"Tamaño escrito de STABLE.SDAT inesperado ({out.tell() - sdat_offset} != {sdat_size})"
                )
            if iso_total > tail_start:
                _copy_raw_range(r._f, out, tail_start, iso_total - tail_start, on_bytes=on_bytes)
    if progress:
        progress(iso_total, iso_total)
    return stats


def main():
    p = argparse.ArgumentParser(description="PS3 SDAT v2 decrypt/encrypt/verify tool")
    sub = p.add_subparsers(dest="cmd", required=True)
    pi = sub.add_parser("info")
    pi.add_argument("sdat", type=Path)
    pd = sub.add_parser("decrypt")
    pd.add_argument("sdat", type=Path)
    pd.add_argument("out", type=Path)
    pd.add_argument("--verify", action="store_true")
    pe = sub.add_parser("encrypt")
    pe.add_argument("dat", type=Path)
    pe.add_argument("out", type=Path)
    pe.add_argument("--template", type=Path, required=True)
    args = p.parse_args()

    if args.cmd == "info":
        with SdatReader(args.sdat) as r:
            h = r.header
            hdr_ok, meta_ok = r.verify_header()
            blk0 = r.read_block(0, verify=True)
            # Roundtrip test on block 0
            bkey0 = h.block_key(0)
            re_enc0 = _aes_cbc_encrypt(bkey0, h.iv, blk0)
            r._f.seek(h.data_offset)
            orig_enc0 = r._f.read(h.block_size)
            rt_ok = re_enc0 == orig_enc0
            print(f"File: {args.sdat}")
            print(f"  NPD v{h.npd_version}, flags={h.flags:#010x}, block_size={h.block_size}, file_size={h.file_size} ({h.block_num} blocks)")
            print(f"  Header CMAC ok={hdr_ok}, Metadata CMAC ok={meta_ok}, Block 0 CMAC ok=True, Block 0 re-encrypt byte-identical={rt_ok}")
            print(f"  Decrypted block 0 first 64 bytes: {blk0[:64].hex(' ')}")
            print(f"  ASCII: {''.join(chr(b) if 32 <= b < 127 else '.' for b in blk0[:64])}")
    elif args.cmd == "decrypt":
        decrypt_sdat(args.sdat, args.out, verify=args.verify)
    elif args.cmd == "encrypt":
        encrypt_sdat(args.dat, args.out, args.template)


if __name__ == "__main__":
    main()
