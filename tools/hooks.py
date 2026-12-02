"""Project hooks for NieR Replicant (PS3, BLJM60223) used by loc.py check."""
import re

TAG_RX = re.compile(r"<[^>\r\n\t]+>")
DUMMY_RX = re.compile(
    r"^(?:レベル[１-４1-4]武器説明|貴重品(?:の説明)?[０-９0-9]+|メモの文章[０-９0-9]+|×|〆☆＠＆％＊※)$"
)

# Exact non-CJK Unicode codepoint ranges shared by FONT_MAIN_JP.PS3.BIN and FONT_MAIN.PS3.BIN (TNOF).
# Covers ASCII (0x20-0x7E), full Latin-1 Supplement (0xA0-0xFF: áéíóúñüÁÉÍÓÚÑÜ¡¿«»ºªçÇ),
# OE/oe, S/s caron, Greek, Cyrillic, and punctuation (‐, —, ―, ‘, ’, “, ”, …, €, ™).
FONT_RANGES = (
    (32, 126), (160, 255), (338, 339), (352, 353),
    (913, 929), (931, 937), (945, 961), (963, 969),
    (1025, 1025), (1040, 1103), (1105, 1105),
    (8208, 8208), (8212, 8213), (8216, 8218), (8220, 8222),
    (8224, 8225), (8229, 8230), (8240, 8240), (8242, 8243),
    (8251, 8251), (8364, 8364), (8451, 8451), (8470, 8470),
    (8481, 8482), (8491, 8491), (8544, 8553), (8592, 8595),
    (8658, 8658), (8660, 8660), (8704, 8704), (8706, 8707),
    (8711, 8712), (8715, 8715), (8721, 8722), (8730, 8730),
    (8733, 8736), (8741, 8741), (8743, 8748), (8750, 8750),
    (8756, 8757), (8765, 8765), (8786, 8786), (8800, 8801),
    (8806, 8807), (8810, 8811), (8834, 8835), (8838, 8839),
    (8869, 8869), (8895, 8895), (8978, 8978), (9312, 9331),
    (9472, 9475), (9484, 9484), (9487, 9488), (9491, 9492),
    (9495, 9496), (9499, 9501), (9504, 9504), (9507, 9509),
    (9512, 9512), (9515, 9516), (9519, 9520), (9523, 9524),
    (9527, 9528), (9531, 9532), (9535, 9535), (9538, 9538),
    (9547, 9547), (9632, 9633), (9650, 9651), (9660, 9661),
    (9670, 9671), (9675, 9675), (9678, 9679), (9711, 9711),
    (9733, 9734), (9792, 9792), (9794, 9794), (9834, 9834),
    (9837, 9837), (9839, 9839),
)
FONT_CPS = {cp for lo, hi in FONT_RANGES for cp in range(lo, hi + 1)}


def excluded(key: str, item: dict | None) -> bool:
    if not item:
        return False
    src = item.get("src", "").strip()
    return bool(DUMMY_RX.match(src))


def missing_chars(key: str, es: str) -> list[str]:
    visible = TAG_RX.sub("", es).replace("\n", "")
    missing = []
    seen = set()
    for ch in visible:
        cp = ord(ch)
        if cp not in FONT_CPS and ch not in seen:
            seen.add(ch)
            missing.append(f"{ch}(U+{cp:04X})")
    return missing


def check(key: str, item: dict, es: str) -> list[tuple[str, str, str]]:
    out = []
    if "\t" in es or "\r" in es:
        out.append(("tsv_delimitador", "T-1", "contiene tabulador o retorno de carro (rompe el TSV)"))
    return out
