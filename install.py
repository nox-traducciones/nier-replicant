#!/usr/bin/env python3
"""Instalador de la traducción al español de NieR Replicant (PS3, BLJM60223).

Con doble clic en nier-replicant-esp-install.exe o en install.bat (Windows),
o desde una terminal:

    python3 install.py                                        menú interactivo
    python3 install.py --rom RUTA [--output SALIDA]           crea copia traducida
    python3 install.py --rom RUTA --in-place                  parchea en sitio con respaldo .bak
    python3 install.py --rom RUTA --western-font              usa la fuente latina compacta del disco

RUTA puede ser:
  - una imagen .iso descifrada de PS3 (p. ej. *.iso o *.desc.iso),
  - la carpeta descomprimida del juego (la que contiene PS3_GAME/),
  - la carpeta PS3_GAME, o
  - el archivo PS3_GAME/USRDIR/MEDIA/STABLE.SDAT directamente.

Por defecto, la copia original nunca se modifica: se crea al lado una copia
traducida («NOMBRE (Español).iso», «NOMBRE (Español)» o «STABLE (Español).SDAT»).
"""
import argparse
import json
import os
import shutil
import sys
from pathlib import Path

if sys.platform == "win32":
    try:
        import ctypes
        ctypes.windll.kernel32.SetConsoleOutputCP(65001)
        ctypes.windll.kernel32.SetConsoleCP(65001)
    except Exception:
        pass
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, "reconfigure"):
            try:
                _stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass

FROZEN = getattr(sys, "frozen", False)
BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
TOOLS_DIR = BASE_DIR / "tools"
if TOOLS_DIR.is_dir():
    sys.path.insert(0, str(TOOLS_DIR))
else:
    sys.path.insert(0, str(BASE_DIR))

from adapter import build_ps3_files_from_sdat, load_translations  # noqa: E402
from cpk import patch_cpk_in_iso, patch_cpk_in_sdat  # noqa: E402
from iso import find_sdat_in_iso  # noqa: E402

TRANSLATION_DIR = BASE_DIR / "translation"
CONFIG = (Path(sys.executable).parent if FROZEN else Path(__file__).resolve().parent) / "install.json"
SDAT_REL_FROM_ROOT = Path("PS3_GAME") / "USRDIR" / "MEDIA" / "STABLE.SDAT"
SDAT_REL_FROM_PS3_GAME = Path("USRDIR") / "MEDIA" / "STABLE.SDAT"


class Error(Exception):
    pass


def _resolve_input(raw_path: Path) -> tuple[str, Path, Path]:
    """Devuelve (modo, raiz_o_archivo, ruta_sdat_o_iso).

    modo:
      - 'iso': imagen .iso descifrada de PS3
      - 'game_dir': carpeta que contiene PS3_GAME/USRDIR/MEDIA/STABLE.SDAT
      - 'ps3_game': carpeta PS3_GAME directamente
      - 'sdat': archivo STABLE.SDAT directamente
    """
    p = raw_path.expanduser()
    if not p.exists():
        raise Error(f"no existe la ruta: {p}")
    if p.is_file():
        if p.suffix.lower() == ".iso":
            return "iso", p, p
        return "sdat", p, p
    if p.is_dir():
        cand_root = p / SDAT_REL_FROM_ROOT
        if cand_root.is_file():
            return "game_dir", p, cand_root
        cand_ps3 = p / SDAT_REL_FROM_PS3_GAME
        if cand_ps3.is_file():
            return "ps3_game", p, cand_ps3
        cand_direct = p / "STABLE.SDAT"
        if cand_direct.is_file():
            return "sdat", cand_direct, cand_direct
        raise Error(
            f"no encontré PS3_GAME/USRDIR/MEDIA/STABLE.SDAT dentro de {p}. "
            "Arrastra tu imagen .iso descifrada, la carpeta del juego (PS3_GAME) "
            "o el archivo STABLE.SDAT."
        )
    raise Error(f"ruta no válida: {p}")


def _default_output(mode: str, src: Path) -> Path:
    if mode == "iso":
        low = src.name.lower()
        for compound in (".dec.iso", ".desc.iso"):
            if low.endswith(compound):
                base = src.name[:-len(compound)]
                suffix = src.name[-len(compound):]
                return src.with_name(f"{base} (Español){suffix}")
        return src.with_name(f"{src.stem} (Español){src.suffix}")
    if mode == "sdat":
        return src.with_name(f"{src.stem} (Español){src.suffix}")
    return src.with_name(f"{src.name} (Español)")


def _make_progress_printer(label: str, log=print):
    state = {"pct": -1}

    def cb(done: int, total: int):
        if total <= 0:
            return
        pct = int(done * 100 // total)
        bucket = (pct // 10) * 10
        if bucket > state["pct"] or (pct == 100 and state["pct"] < 100):
            state["pct"] = 100 if pct == 100 else bucket
            log(f"  {label}: {state['pct']} %")

    return cb


def _copy_game_tree_without_sdat(src_dir: Path, dst_dir: Path, sdat_src: Path, log=print) -> None:
    sdat_resolved = sdat_src.resolve()
    log(f"Copiando archivos del juego a {dst_dir.name} (sin duplicar STABLE.SDAT)...")
    for root, dirs, files in os.walk(src_dir):
        rel = Path(root).relative_to(src_dir)
        target_dir = dst_dir / rel
        target_dir.mkdir(parents=True, exist_ok=True)
        for fname in files:
            fsrc = Path(root) / fname
            if fsrc.resolve() == sdat_resolved:
                continue
            fdst = target_dir / fname
            shutil.copy2(fsrc, fdst)


def patch_game(
    rom_path: str | Path,
    output: str | Path | None = None,
    in_place: bool = False,
    western_font: bool = False,
    log=print,
) -> Path:
    mode, src_root, sdat_src = _resolve_input(Path(rom_path))

    if not TRANSLATION_DIR.is_dir():
        raise Error(f"no se encontró la carpeta de traducción ({TRANSLATION_DIR})")

    log("Cargando traducción al español...")
    translations = load_translations(TRANSLATION_DIR)
    if not translations:
        raise Error("la carpeta translation/ no contiene archivos de traducción")
    log(f"  {len(translations):,} líneas cargadas.".replace(",", "."))

    sdat_offset = 0
    sdat_size = 0
    if mode == "iso":
        log(f"Analizando imagen ISO {sdat_src.name}...")
        sdat_offset, sdat_size = find_sdat_in_iso(sdat_src)
        log(f"  STABLE.SDAT localizado en el .iso (offset {sdat_offset:#x}, {sdat_size / (1024 ** 3):.2f} GiB).")

    log("Leyendo y validando STABLE.SDAT...")
    replacements = build_ps3_files_from_sdat(
        sdat_src,
        translations=translations,
        use_western_font=western_font,
        base_offset=sdat_offset,
    )
    font_note = " + fuente latina compacta" if western_font else ""
    log(f"  {len(replacements)} archivos preparados en memoria{font_note}.")

    if mode == "iso":
        if in_place:
            if output:
                raise Error("no se puede combinar --in-place con --output")
            backup = sdat_src.with_name(sdat_src.name + ".bak")
            if not backup.exists():
                log(f"Creando respaldo del .iso original en {backup.name}...")
                shutil.copy2(sdat_src, backup)
            else:
                log(f"Respaldo original ya existente: {backup.name} (se conserva intacto).")
            out_iso = sdat_src
        else:
            out_iso = Path(output).expanduser() if output else _default_output(mode, src_root)
            if out_iso.resolve() == src_root.resolve():
                raise Error("la salida no puede sobrescribir el .iso original (usa --in-place si quieres reemplazarlo)")
        log(f"Generando {out_iso.name} (tarda 1-2 minutos)...")
        tmp_iso = out_iso.with_name(out_iso.name + ".tmp")
        try:
            stats = patch_cpk_in_iso(
                sdat_src,
                tmp_iso,
                sdat_offset,
                sdat_size,
                replacements,
                progress=_make_progress_printer("Escribiendo ISO traducida", log=log),
            )
            tmp_iso.replace(out_iso)
        except BaseException:
            tmp_iso.unlink(missing_ok=True)
            raise
        result_path = out_iso
    else:
        if in_place:
            if output:
                raise Error("no se puede combinar --in-place con --output")
            backup = sdat_src.with_name(sdat_src.name + ".bak")
            if not backup.exists():
                log(f"Creando respaldo del original en {backup.name}...")
                shutil.copy2(sdat_src, backup)
            else:
                log(f"Respaldo original ya existente: {backup.name} (se conserva intacto).")
            out_sdat = sdat_src
            result_path = src_root
        else:
            dst = Path(output).expanduser() if output else _default_output(mode, src_root)
            if dst.resolve() == src_root.resolve():
                raise Error("la salida no puede sobrescribir la original (usa --in-place si quieres reemplazarla)")
            if mode == "sdat":
                out_sdat = dst
                result_path = dst
            else:
                if dst.exists() and any(dst.iterdir()):
                    raise Error(f"la carpeta de destino ya existe y no está vacía: {dst}")
                _copy_game_tree_without_sdat(src_root, dst, sdat_src, log=log)
                rel_sdat = sdat_src.resolve().relative_to(src_root.resolve())
                out_sdat = dst / rel_sdat
                result_path = dst

        log("Generando STABLE.SDAT traducido (~4,1 GB, tarda 1-2 minutos)...")
        tmp_sdat = out_sdat.with_name(out_sdat.name + ".tmp")
        try:
            stats = patch_cpk_in_sdat(
                sdat_src,
                tmp_sdat,
                replacements,
                progress=_make_progress_printer("Escribiendo STABLE.SDAT", log=log),
            )
            tmp_sdat.replace(out_sdat)
        except BaseException:
            tmp_sdat.unlink(missing_ok=True)
            raise

    log(
        f"Listo: {result_path}\n"
        f"  Archivos actualizados: {stats['in_place']} en su sitio, {stats['relocated']} reubicado(s) "
        f"({stats['reencrypted_blocks']} bloques re-cifrados)."
    )
    log("\nNota para RPCS3: activa 'Write Color Buffers' en la configuración de GPU para evitar fallos gráficos.")
    return result_path


def load_config() -> dict:
    try:
        return json.loads(CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_config(cfg: dict) -> None:
    try:
        CONFIG.write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    except OSError:
        pass


def ask_path(question: str, previous: str | None = None) -> str | None:
    extra = f" [Enter: {previous}]" if previous else ""
    r = input(f"{question}{extra}\n> ").strip().strip('"').strip("'")
    return r or previous


def menu(in_place: bool = False, western_font: bool = False) -> None:
    print("Traducción al español de NieR Replicant (PS3, BLJM60223)\n")
    print("Crea una copia traducida de tu juego al lado de la original (la original no se toca).\n")
    cfg = load_config()
    rom = ask_path(
        "Arrastra aquí tu .iso descifrado, la carpeta del juego (PS3_GAME) o STABLE.SDAT y presiona Enter:",
        cfg.get("rom"),
    )
    if not rom:
        raise Error("falta la ruta del juego")
    cfg["rom"] = rom
    save_config(cfg)
    patch_game(rom, in_place=in_place, western_font=western_font)


def pause() -> None:
    if FROZEN:
        try:
            input("\nPresiona Enter para salir.")
        except (KeyboardInterrupt, EOFError):
            pass


def main() -> None:
    p = argparse.ArgumentParser(
        description="Instala la traducción al español de NieR Replicant (PS3, BLJM60223)."
    )
    p.add_argument(
        "--rom",
        help="imagen .iso descifrada, carpeta descomprimida del juego (con PS3_GAME/) o archivo STABLE.SDAT",
    )
    p.add_argument("--output", help="ruta de salida para la copia traducida")
    p.add_argument(
        "--in-place",
        action="store_true",
        help="parchea el archivo original directamente (crea respaldo .bak antes)",
    )
    p.add_argument(
        "--western-font",
        action="store_true",
        help="sustituye la fuente japonesa por la fuente latina compacta incluida en el disco",
    )
    args = p.parse_args()

    try:
        if not args.rom:
            menu(in_place=args.in_place, western_font=args.western_font)
            pause()
        else:
            patch_game(
                args.rom,
                output=args.output,
                in_place=args.in_place,
                western_font=args.western_font,
            )
    except (Error, ValueError, KeyError, OSError) as e:
        print(f"\nError: {e}")
        pause()
        sys.exit(1)
    except (KeyboardInterrupt, EOFError):
        print("\nCancelado.")
        pause()
        sys.exit(130)


if __name__ == "__main__":
    main()
