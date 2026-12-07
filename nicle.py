#!/usr/bin/env python3
"""Nicle - gestor de archivos para terminal (estilo nnn) con iconos Nerd Fonts
y colores pastel por tipo de archivo.

Escrito en Python puro (solo biblioteca estándar, vía curses) para que sea
liviano y no dependa de nada externo.

Atajos:
    Flechas ↑ / ↓        mover cursor
    Shift + ↑ / ↓        seleccionar varios (rango)
    Espacio              marcar / desmarcar el elemento actual
    Enter / →            entrar a carpeta o abrir archivo (xdg-open)
    Backspace / ←        ir a la carpeta superior
    c                    copiar (selección o elemento actual)
    x                    cortar
    v                    pegar en la carpeta actual
    d                    eliminar (pide confirmación)
    r                    renombrar
    .                    mostrar / ocultar archivos ocultos
    Esc                  limpiar selección
    q / Ctrl+C           salir
"""

from __future__ import annotations

import curses
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

# ───────────────────────────── Colores pastel (RGB) ───────────────────────

# curses solo permite color real (24 bit) en terminales con soporte; si no,
# se hace un mapeo aproximado a los 256 colores más cercanos más abajo.
PASTEL_RGB = {
    "folder": (137, 207, 240),   # celeste pastel
    "image": (255, 235, 130),    # amarillo
    "text": (196, 167, 231),     # lila pastel
    "archive": (152, 224, 173),  # verde pastel
    "code": (255, 182, 213),     # rosa pastel
    "other": (205, 205, 205),    # gris claro
    "dim": (130, 130, 130),      # gris para textos secundarios
}

HINTS = (
    " \u2191\u2193 mover  \u23ce abrir  \u232b atr\u00e1s  c copiar  x cortar  "
    "v pegar  d borrar  r renombrar  espacio marcar  . ocultos  q salir"
)

# ───────────────────────────── Tipos / iconos ─────────────────────────────

ARCHIVE_SUFFIXES = (
    ".tar.gz", ".tar.bz2", ".tar.xz", ".tar.zst", ".tar.lz", ".tgz", ".tbz2",
    ".txz", ".tar", ".zip", ".rar", ".7z", ".gz", ".bz2", ".xz", ".zst",
    ".lz", ".lz4", ".cab", ".z",
)

IMAGE_EXTS = {
    "png", "jpg", "jpeg", "gif", "svg", "img", "bmp", "webp", "ico", "tiff",
    "tif", "avif", "heic", "xcf", "psd", "raw", "jfif",
}

TEXT_EXTS = {
    "pdf", "txt", "epub", "md", "markdown", "rtf", "doc", "docx", "odt",
    "log", "csv", "mobi", "djvu", "text", "ods", "odp", "ppt", "pptx",
    "xls", "xlsx", "rst", "org", "tex",
}

CODE_EXTS = {
    "c", "h", "cpp", "cc", "cxx", "hpp", "hh", "py", "pyw", "ipynb", "js",
    "mjs", "cjs", "jsx", "ts", "tsx", "html", "htm", "css", "scss", "sass",
    "less", "rs", "go", "java", "kt", "kts", "swift", "rb", "php", "lua",
    "pl", "pm", "sh", "bash", "zsh", "fish", "ps1", "bat", "cmd", "cs", "fs",
    "vb", "dart", "r", "jl", "hs", "ml", "scala", "clj", "ex", "exs", "erl",
    "sql", "json", "yaml", "yml", "toml", "xml", "ini", "cfg", "conf", "vue",
    "svelte", "asm", "s", "zig", "nim", "v", "cmake", "gradle", "groovy",
    "m", "mm", "vim", "el", "lisp", "scm", "rkt", "tcl", "awk", "sed",
    "proto", "graphql", "gql", "tf", "nix", "d", "ada", "adb", "pas", "cob",
    "f90", "f", "vhd", "vhdl", "sol", "wasm", "wat",
}

SPECIAL_CODE_NAMES = {
    "makefile", "dockerfile", "cmakelists.txt", ".bashrc", ".zshrc",
    ".gitignore", ".vimrc", ".profile", ".gitconfig", ".bash_profile",
    ".zprofile", "pkgbuild",
}

CODE_ICONS = {
    "py": "\uE73C", "pyw": "\uE73C", "ipynb": "\uE73C",
    "rs": "\uE7A8",
    "js": "\uE74E", "mjs": "\uE74E", "cjs": "\uE74E", "jsx": "\uE74E",
    "ts": "\uE628", "tsx": "\uE628",
    "html": "\uE736", "htm": "\uE736",
    "css": "\uE749", "scss": "\uE749", "sass": "\uE749", "less": "\uE749",
    "c": "\uE61E", "h": "\uE61E",
    "cpp": "\uE61D", "cc": "\uE61D", "cxx": "\uE61D", "hpp": "\uE61D", "hh": "\uE61D",
    "java": "\uE738",
    "go": "\uE627",
    "sh": "\uF489", "bash": "\uF489", "zsh": "\uF489", "fish": "\uF489",
    "json": "\uE60B",
    "php": "\uE73D",
    "rb": "\uE739",
    "lua": "\uE620",
}
CODE_ICON_DEFAULT = "\uF121"

ICON_FOLDER = "\uF07B"
ICON_ARCHIVE = "\uF1C6"
ICON_IMAGE = "\uF1C5"
ICON_PDF = "\uF1C1"
ICON_MD = "\uE73E"
ICON_EBOOK = "\uF02D"
ICON_TEXT_DEFAULT = "\uF15C"
ICON_OTHER = "\uF15B"


def ext_of(lower_name: str) -> str:
    # soporta extensiones compuestas simples (p.ej. "archivo.tar.gz" -> "gz")
    return Path(lower_name).suffix.lstrip(".")


def classify(name: str, is_dir: bool) -> tuple[str, str]:
    """Devuelve (kind, icon) para un nombre de archivo."""
    if is_dir:
        return "folder", ICON_FOLDER
    lower = name.lower()
    if lower.endswith(ARCHIVE_SUFFIXES):
        return "archive", ICON_ARCHIVE
    if lower in SPECIAL_CODE_NAMES:
        return "code", "\uF121"
    ext = ext_of(lower)
    if ext in IMAGE_EXTS:
        return "image", ICON_IMAGE
    if ext in TEXT_EXTS:
        if ext == "pdf":
            icon = ICON_PDF
        elif ext in ("md", "markdown"):
            icon = ICON_MD
        elif ext in ("epub", "mobi", "djvu"):
            icon = ICON_EBOOK
        else:
            icon = ICON_TEXT_DEFAULT
        return "text", icon
    if ext in CODE_EXTS:
        return "code", CODE_ICONS.get(ext, CODE_ICON_DEFAULT)
    return "other", ICON_OTHER


# ───────────────────────────── Utilidades ─────────────────────────────────

def human_size(n: int) -> str:
    units = ("B", "KB", "MB", "GB", "TB")
    v = float(n)
    i = 0
    while v >= 1024.0 and i < 4:
        v /= 1024.0
        i += 1
    return f"{n} B" if i == 0 else f"{v:.1f} {units[i]}"


def unique_dest(dest_dir: Path, name: str) -> Path:
    """Ruta libre dentro de dest_dir; agrega " (copia)", " (copia 2)", ... si ya existe."""
    first = dest_dir / name
    if not first.exists() and not first.is_symlink():
        return first
    p = Path(name)
    stem, suffix = p.stem, p.suffix
    n = 1
    while True:
        label = " (copia)" if n == 1 else f" (copia {n})"
        cand = dest_dir / f"{stem}{label}{suffix}"
        if not cand.exists() and not cand.is_symlink():
            return cand
        n += 1


def remove_path(p: Path) -> None:
    if p.is_symlink():
        p.unlink()
    elif p.is_dir():
        shutil.rmtree(p)
    else:
        p.unlink()


def copy_recursive(src: Path, dst: Path) -> None:
    if src.is_symlink():
        target = os.readlink(src)
        os.symlink(target, dst)
    elif src.is_dir():
        dst.mkdir(parents=True, exist_ok=True)
        for child in src.iterdir():
            copy_recursive(child, dst / child.name)
    else:
        shutil.copy2(src, dst)


# ───────────────────────────── Modelo ──────────────────────────────────────

@dataclass
class Entry:
    name: str
    path: Path
    is_dir: bool
    kind: str
    icon: str
    size: int = 0


def load_dir(path: Path, show_hidden: bool) -> list[Entry]:
    entries: list[Entry] = []
    try:
        it = os.scandir(path)
    except OSError:
        return entries
    with it:
        for de in it:
            name = de.name
            if not show_hidden and name.startswith("."):
                continue
            try:
                is_dir = de.is_dir(follow_symlinks=True)
            except OSError:
                is_dir = False
            try:
                size = 0 if is_dir else de.stat(follow_symlinks=True).st_size
            except OSError:
                size = 0
            kind, icon = classify(name, is_dir)
            entries.append(Entry(name, Path(de.path), is_dir, kind, icon, size))
    entries.sort(key=lambda e: (not e.is_dir, e.name.lower()))
    return entries


@dataclass
class App:
    cwd: Path
    entries: list[Entry] = field(default_factory=list)
    cursor: int = 0
    offset: int = 0
    selected: set[Path] = field(default_factory=set)
    anchor: int | None = None
    clipboard: list[Path] = field(default_factory=list)
    cut: bool = False
    show_hidden: bool = False
    status: str = ""

    def current(self) -> Entry | None:
        if 0 <= self.cursor < len(self.entries):
            return self.entries[self.cursor]
        return None

    def reload(self, keep: str | None = None) -> None:
        keep_name = keep
        if keep_name is None:
            cur = self.current()
            keep_name = cur.name if cur else None
        self.entries = load_dir(self.cwd, self.show_hidden)
        fallback = min(self.cursor, max(len(self.entries) - 1, 0))
        self.cursor = fallback
        if keep_name is not None:
            for i, e in enumerate(self.entries):
                if e.name == keep_name:
                    self.cursor = i
                    break
        self.anchor = None
        self.selected = {p for p in self.selected if p.exists() or p.is_symlink()}

    def change_dir(self, new: Path, select: str | None = None) -> None:
        entries = load_dir(new, self.show_hidden)
        self.cwd = new
        self.entries = entries
        self.cursor = 0
        if select is not None:
            for i, e in enumerate(self.entries):
                if e.name == select:
                    self.cursor = i
                    break
        self.offset = 0
        self.selected.clear()
        self.anchor = None

    def go_parent(self) -> None:
        parent = self.cwd.parent
        if parent != self.cwd:
            name = self.cwd.name
            self.change_dir(parent, name)

    def enter(self) -> None:
        cur = self.current()
        if cur is None:
            return
        if cur.is_dir:
            self.change_dir(cur.path)
        else:
            try:
                subprocess.Popen(
                    ["xdg-open", str(cur.path)],
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                self.status = "Abriendo con xdg-open..."
            except OSError as e:
                self.status = f"No se pudo abrir (xdg-open): {e}"

    def move_cursor(self, delta: int, extend: bool) -> None:
        if not self.entries:
            return
        old = self.cursor
        new = max(0, min(len(self.entries) - 1, old + delta))
        if extend:
            if self.anchor is None:
                self.anchor = old
            a = self.anchor
            self.cursor = new
            lo, hi = min(a, new), max(a, new)
            self.selected = {self.entries[i].path for i in range(lo, hi + 1)}
        else:
            self.anchor = None
            self.cursor = new

    def toggle_current(self) -> None:
        cur = self.current()
        if cur is not None:
            if cur.path in self.selected:
                self.selected.discard(cur.path)
            else:
                self.selected.add(cur.path)
        self.move_cursor(1, False)

    def targets(self) -> list[Path]:
        if self.selected:
            return [e.path for e in self.entries if e.path in self.selected]
        cur = self.current()
        return [cur.path] if cur is not None else []

    def copy_or_cut(self, cut: bool) -> None:
        t = self.targets()
        if not t:
            return
        self.clipboard = t
        self.cut = cut
        verbo = "listos para mover (usa v)" if cut else "copiados (usa v)"
        self.status = f"{len(t)} elemento(s) {verbo}"
        self.selected.clear()
        self.anchor = None

    def paste(self) -> None:
        if not self.clipboard:
            self.status = "El portapapeles está vacío"
            return
        items = list(self.clipboard)
        ok = 0
        errs: list[str] = []
        for src in items:
            name = src.name
            if self.cut and src.parent == self.cwd:
                continue
            is_dir = src.is_dir() and not src.is_symlink()
            if is_dir and self.cwd == src or (is_dir and str(self.cwd).startswith(str(src) + os.sep)):
                errs.append(f"{name}: no se puede pegar una carpeta dentro de sí misma")
                continue
            dest = unique_dest(self.cwd, name)
            try:
                if self.cut:
                    try:
                        src.rename(dest)
                    except OSError:
                        copy_recursive(src, dest)
                        remove_path(src)
                else:
                    copy_recursive(src, dest)
                ok += 1
            except OSError as e:
                errs.append(f"{name}: {e}")
        if self.cut:
            self.clipboard = []
            self.cut = False
        self.reload()
        if errs:
            self.status = f"{ok} pegados, {len(errs)} con error: {errs[0]}"
        else:
            self.status = f"{ok} elemento(s) pegados"


# ───────────────────────────── Interfaz (curses) ──────────────────────────

# Pares de color: 1=carpeta 2=imagen 3=texto 4=comprimido 5=codigo 6=otro
# 7=atenuado(dim) 8..13 = las mismas pero en reverso para el cursor
KIND_PAIR = {
    "folder": 1, "image": 2, "text": 3, "archive": 4, "code": 5, "other": 6,
}


def closest_256(rgb: tuple[int, int, int]) -> int:
    """Aproxima un color RGB al color más cercano de la paleta de 256 (cubo 6x6x6)."""
    def to_level(c: int) -> int:
        # niveles del cubo de color: 0,95,135,175,215,255
        levels = [0, 95, 135, 175, 215, 255]
        return min(range(6), key=lambda i: abs(levels[i] - c))

    r, g, b = (to_level(c) for c in rgb)
    return 16 + 36 * r + 6 * g + b


def setup_colors() -> None:
    curses.start_color()
    curses.use_default_colors()
    can_truecolor = curses.COLORS >= 256 and curses.can_change_color() and os.environ.get(
        "COLORTERM"
    ) in ("truecolor", "24bit")

    kinds = ["folder", "image", "text", "archive", "code", "other", "dim"]
    base_custom_color = 20  # slots de color personalizados, por encima de los 16 básicos

    for i, kind in enumerate(kinds, start=1):
        r, g, b = PASTEL_RGB[kind]
        if can_truecolor:
            color_id = base_custom_color + i
            try:
                curses.init_color(
                    color_id, int(r / 255 * 1000), int(g / 255 * 1000), int(b / 255 * 1000)
                )
                curses.init_pair(i, color_id, -1)
                curses.init_pair(i + 10, -1, color_id)  # version "reverso" para el cursor
                continue
            except curses.error:
                pass
        # Alternativa: paleta de 256 colores (no requiere init_color)
        c256 = closest_256((r, g, b))
        try:
            curses.init_pair(i, c256, -1)
            curses.init_pair(i + 10, 0, c256)
        except curses.error:
            curses.init_pair(i, curses.COLOR_WHITE, -1)
            curses.init_pair(i + 10, curses.COLOR_BLACK, curses.COLOR_WHITE)


def kind_attr(kind: str, reversed_: bool) -> int:
    pair = KIND_PAIR.get(kind, 6)
    if reversed_:
        return curses.color_pair(pair + 10)
    return curses.color_pair(pair)


def dim_attr() -> int:
    return curses.color_pair(7)


def safe_addstr(win, y: int, x: int, text: str, attr: int, max_w: int) -> None:
    if max_w <= 0 or y < 0 or x < 0:
        return
    text = text[:max_w]
    try:
        win.addstr(y, x, text, attr)
    except curses.error:
        # curses puede fallar al escribir la última celda de la pantalla; se ignora.
        pass


def draw(stdscr, app: App) -> None:
    stdscr.erase()
    rows, cols = stdscr.getmaxyx()

    if cols < 20 or rows < 5:
        safe_addstr(stdscr, 0, 0, "Terminal muy pequeña", curses.A_NORMAL, cols)
        stdscr.refresh()
        return

    list_h = rows - 2
    split = cols >= 70
    left_w = cols // 2 if split else cols
    row_w = (left_w - 1) if split else cols

    if app.cursor < app.offset:
        app.offset = app.cursor
    if app.cursor >= app.offset + list_h:
        app.offset = app.cursor + 1 - list_h
    app.offset = max(0, app.offset)

    total = len(app.entries)
    pos = app.cursor + 1 if total else 0
    header = f" {app.cwd}  [{pos}/{total}]"
    if app.selected:
        header += f"  ({len(app.selected)} marcados)"
    safe_addstr(stdscr, 0, 0, header, kind_attr("folder", False) | curses.A_BOLD, cols)

    if not app.entries:
        safe_addstr(stdscr, 1, 0, "  (carpeta vacía)", dim_attr(), cols)

    for i in range(list_h):
        idx = app.offset + i
        if idx >= len(app.entries):
            break
        e = app.entries[idx]
        sel = "*" if e.path in app.selected else " "
        clip = ("x" if app.cut else "c") if e.path in app.clipboard else " "
        disp = f"{e.name}/" if e.is_dir else e.name
        label = f" {sel}{clip} {e.icon} {disp}"
        label = label[:row_w].ljust(row_w)
        is_cur = idx == app.cursor
        attr = kind_attr(e.kind, is_cur)
        safe_addstr(stdscr, i + 1, 0, label, attr, row_w)

    preview_path: Path | None = None
    if split:
        for r in range(1, list_h + 1):
            safe_addstr(stdscr, r, left_w - 1, "\u2502", dim_attr(), 1)
        px = left_w + 1
        pw = cols - px
        cur = app.current()
        if cur is not None and pw > 0:
            title = f"{cur.icon} {cur.name}"
            safe_addstr(stdscr, 1, px, title, kind_attr(cur.kind, False) | curses.A_BOLD, pw)
            safe_addstr(stdscr, 2, px, f"Tipo:   {kind_label(cur.kind)}", dim_attr(), pw)
            if cur.is_dir:
                try:
                    n = sum(1 for _ in os.scandir(cur.path))
                except OSError:
                    n = 0
                info = f"Items:  {n}"
            else:
                info = f"Tamaño: {human_size(cur.size)}"
            safe_addstr(stdscr, 3, px, info, dim_attr(), pw)
            preview_path = cur.path

    status = f" {app.status}" if app.status else HINTS
    safe_addstr(stdscr, rows - 1, 0, status.ljust(cols), dim_attr(), cols)
    stdscr.refresh()


def kind_label(kind: str) -> str:
    return {
        "folder": "Carpeta",
        "image": "Imagen",
        "text": "Documento / texto",
        "archive": "Comprimido",
        "code": "Código",
        "other": "Archivo",
    }.get(kind, "Archivo")


def prompt(stdscr, label: str, initial: str = "") -> str | None:
    rows, cols = stdscr.getmaxyx()
    curses.curs_set(1)
    buf = list(initial)
    try:
        while True:
            text = f" {label}{''.join(buf)}"
            safe_addstr(stdscr, rows - 1, 0, text.ljust(cols), kind_attr("image", False), cols)
            stdscr.move(rows - 1, min(cols - 1, len(f" {label}") + len(buf)))
            stdscr.refresh()
            ch = stdscr.get_wch()
            if ch in ("\n", "\r") or ch == curses.KEY_ENTER:
                return "".join(buf)
            if ch == "\x1b":
                return None
            if ch in ("\x7f", "\b") or ch == curses.KEY_BACKSPACE:
                if buf:
                    buf.pop()
                continue
            if isinstance(ch, str) and ch.isprintable():
                buf.append(ch)
    finally:
        curses.curs_set(0)


def confirm(stdscr, msg: str) -> bool:
    rows, cols = stdscr.getmaxyx()
    safe_addstr(stdscr, rows - 1, 0, f" {msg}".ljust(cols), kind_attr("image", False), cols)
    stdscr.refresh()
    while True:
        ch = stdscr.get_wch()
        if isinstance(ch, str) and ch.lower() in ("s", "y"):
            return True
        if isinstance(ch, str) or ch in (curses.KEY_ENTER,):
            return False


SHIFT_UP_CODES = {curses.KEY_SR, 337}
SHIFT_DOWN_CODES = {curses.KEY_SF, 336}


def handle_key(stdscr, app: App, ch) -> bool:
    """Devuelve True si hay que salir."""
    app.status = ""

    if ch in SHIFT_UP_CODES:
        app.move_cursor(-1, True)
        return False
    if ch in SHIFT_DOWN_CODES:
        app.move_cursor(1, True)
        return False
    if ch == curses.KEY_UP:
        app.move_cursor(-1, False)
        return False
    if ch == curses.KEY_DOWN:
        app.move_cursor(1, False)
        return False
    if ch == curses.KEY_PPAGE:
        rows, _ = stdscr.getmaxyx()
        app.move_cursor(-(max(rows - 3, 1)), False)
        return False
    if ch == curses.KEY_NPAGE:
        rows, _ = stdscr.getmaxyx()
        app.move_cursor(max(rows - 3, 1), False)
        return False
    if ch == curses.KEY_HOME:
        app.move_cursor(-10_000_000, False)
        return False
    if ch == curses.KEY_END:
        app.move_cursor(10_000_000, False)
        return False
    if ch in (curses.KEY_LEFT, curses.KEY_BACKSPACE, 127, 8):
        app.go_parent()
        return False
    if ch in (curses.KEY_RIGHT, 10, 13, curses.KEY_ENTER):
        app.enter()
        return False
    if ch == 27:  # Esc
        app.selected.clear()
        app.anchor = None
        return False
    if ch == ord(" "):
        app.toggle_current()
        return False
    if ch in (3,):  # Ctrl+C
        return True

    if isinstance(ch, str):
        c = ch
    elif 0 <= ch < 256:
        c = chr(ch)
    else:
        c = ""

    if c == "q":
        return True
    if c == ".":
        app.show_hidden = not app.show_hidden
        app.reload()
        return False
    if c == "c":
        app.copy_or_cut(False)
        return False
    if c == "x":
        app.copy_or_cut(True)
        return False
    if c == "v":
        app.paste()
        return False
    if c == "d":
        targets = app.targets()
        if targets:
            if len(targets) == 1:
                msg = f'¿Eliminar "{targets[0].name}"? [s/N]'
            else:
                msg = f"¿Eliminar {len(targets)} elementos? [s/N]"
            if confirm(stdscr, msg):
                errs = 0
                for p in targets:
                    try:
                        remove_path(p)
                    except OSError:
                        errs += 1
                app.selected.clear()
                app.clipboard = [p for p in app.clipboard if p.exists() or p.is_symlink()]
                app.reload()
                if errs:
                    app.status = f"{len(targets) - errs} eliminados, {errs} con error"
                else:
                    app.status = f"{len(targets)} elemento(s) eliminados"
        return False
    if c == "r":
        cur = app.current()
        if cur is not None:
            new = prompt(stdscr, "Renombrar a: ", cur.name)
            if new is not None:
                new = new.strip()
                if not new or new == cur.name:
                    pass
                elif "/" in new:
                    app.status = "El nombre no puede contener '/'"
                else:
                    dest = app.cwd / new
                    if dest.exists() or dest.is_symlink():
                        app.status = f'Ya existe "{new}"'
                    else:
                        try:
                            cur.path.rename(dest)
                            app.selected.clear()
                            app.reload(new)
                            app.status = f'Renombrado a "{new}"'
                        except OSError as e:
                            app.status = f"Error al renombrar: {e}"
        return False
    return False


def run(stdscr, start: Path) -> None:
    curses.curs_set(0)
    stdscr.keypad(True)
    setup_colors()
    stdscr.nodelay(False)

    app = App(cwd=start)
    app.reload()

    while True:
        draw(stdscr, app)
        try:
            ch = stdscr.get_wch()
        except curses.error:
            continue
        if handle_key(stdscr, app, ch):
            break


def main() -> int:
    start = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else Path.cwd()
    if not start.is_dir():
        start = Path.cwd()
    start = start.resolve()
    curses.wrapper(run, start)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())