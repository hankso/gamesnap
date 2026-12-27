#!/usr/bin/env python3
#
# File: GSnap.py
# Author: Hankso
# Webpage: https://github.com/hankso
# Time: 2026/4/1 0:16:44
#
# Notes: --output-filename/folder-name must match pyproject.toml:project.name
#
# nuitka-project: --mode=onefile
# nuitka-project: --remove-output
# nuitka-project: --output-dir=build
# nuitka-project: --output-filename=GameSnap
# nuitka-project: --output-folder-name=GameSnap
# nuitka-project: --report=build/report.xml
# nuitka-project: --python-flag=-u
#
# nuitka-project: --enable-plugin=tk-inter
# nuitka-project: --include-package=rich._unicode_data
# nuitka-project: --include-package-data=ttkbootstrap.assets
# nuitka-project: --include-data-files=pyproject.toml=./
# nuitka-project: --include-data-files=GSnap.png=./
#
# nuitka-project: --nofollow-import-to=PIL.TiffPImagePlugin
# nuitka-project: --nofollow-import-to=PIL.WebPImagePlugin
# nuitka-project: --nofollow-import-to=PIL.GifImagePlugin
# nuitka-project: --nofollow-import-to=PIL.BlpImagePlugin
# nuitka-project: --nofollow-import-to=PIL.DdsImagePlugin
# nuitka-project: --nofollow-import-to=PIL.EpsImagePlugin
# nuitka-project: --nofollow-import-to=PIL.PdfParser
#
# nuitka-project-if: {OS} == 'Darwin':
#    nuitka-project: --mode=app
#    nuitka-project: --macos-app-icon=GSnap.png
# nuitka-project-if: {OS} != 'Darwin' and __import__('shutil').which('upx') is not None:
#    nuitka-project: --enable-plugin=upx
#    nuitka-project: --onefile-no-compression
# nuitka-project-if: {OS} == 'Windows' and os.getenv('SUBSYSTEM', 'CUI') == 'CUI':
#    nuitka-project: --windows-console-mode=force
#    nuitka-project: --windows-icon-from-ico=GSnap.png
# nuitka-project-if: {OS} == 'Windows' and os.getenv('SUBSYSTEM', 'CUI') == 'GUI':
#    nuitka-project: --windows-console-mode=attach
#    nuitka-project: --windows-icon-from-ico=GSnap.png
#    nuitka-project: --output-filename=GameSnapGUI
#    nuitka-project: --output-folder-name=GameSnapGUI
#    nuitka-project: --report=build/report-gui.xml

# built-in
import os
import re
import bz2
import csv
import sys
import enum
import json
import lzma
import math
import time
import zlib
import queue
import types
import atexit
import ctypes
import random
import signal
import shutil
import struct
import typing
import fnmatch
import gettext
import hashlib
import inspect
import logging
import pathlib
import tarfile
import tomllib
import zipfile
import argparse
import platform
import tempfile
import functools
import itertools
import threading
import subprocess
import http.server
import dataclasses
import configparser
import tkinter as tk
import urllib.parse
import urllib.request
import ctypes.wintypes
from io import BufferedWriter, TextIOWrapper, StringIO
from stat import filemode
from tkinter import font, filedialog, simpledialog, messagebox
from datetime import datetime
from importlib import metadata, import_module
from contextlib import suppress, contextmanager
from collections import deque
from concurrent.futures import ThreadPoolExecutor

# required: psutil msgpack pystray keyboard textual watchdog ttkbootstrap
import psutil
import msgpack
import keyboard
import textual.app
import textual.widgets
import watchdog.events
import watchdog.observers
import ttkbootstrap as ttk
from PIL import Image, ImageTk, ImageDraw, ImageFont, ImageGrab
from rich import print as rprint
from pystray import Icon, Menu, MenuItem
from rich.align import Align as RichAlign
from rich.logging import Text as RichText, RichHandler
from ttkbootstrap.widgets.scrolled import ScrolledText
if sys.version_info >= (3, 14):
    from compression import zstd
else:
    from backports import zstd
if typing.TYPE_CHECKING:
    import textual.events
    import textual.screen
    import textual.widget
    import textual.message
    import textual.binding
    import textual.reactive
    import textual.containers
    import textual.coordinate


def try_import(name: str) -> types.ModuleType | None:
    with suppress(ImportError):
        return import_module(name)


# optional: rich-pixels, rich-argparse, json_repair
if typing.TYPE_CHECKING:
    import rich_argparse, json_repair, winsound, winreg, msvcrt, fcntl, pty  # noqa: E401
try:
    from rich_pixels import Pixels as RichPixels
except ImportError:
    RichPixels = None
rich_argparse = try_import('rich_argparse')     # noqa: F811
json_repair = try_import('json_repair')         # noqa: F811
winsound = try_import('winsound')               # noqa: F811 windows only
winreg = try_import('winreg')                   # noqa: F811 windows only
msvcrt = try_import('msvcrt')                   # noqa: F811 windows only
fcntl = try_import('fcntl')                     # noqa: F811 posix only
pty = try_import('pty')                         # noqa: F811 posix only


class Path(pathlib.Path):
    '''Wrapping on pathlib.Path to ensure posix flavour __str__'''
    def __str__(self) -> str:
        return super().__str__().replace(os.path.sep, '/')

    def mkdirp(self, mode=0o777) -> typing.Self:
        return self.mkdir(mode, parents=True, exist_ok=True) or self

    def touchp(self, mode=0o666) -> typing.Self:
        return self.parent.mkdirp() and self.touch(mode, exist_ok=True) or self


def abspath(path: typing.Any) -> Path:
    '''Expand environ vars and user home directory and resolve the path'''
    return Path(os.path.expandvars(str(path).strip('\'" \n\r\t'))).expanduser().resolve()


def getmeta(root: str | Path = '.', pkg: str = 'gamesnap') -> tuple[str, str, str, str, str]:
    '''Load metadata from dist-info or pyproject.toml'''
    with suppress(metadata.PackageNotFoundError, KeyError):
        meta: dict = metadata.metadata(pkg).json  # case insensitive
        for key in ('author', 'maintainer'):
            if key in meta or (email := key + '_email') in meta:
                k, v = (key in meta) - (email in meta), f'{meta.get(key)} <{meta.get(email)}>'
                authors = {-1: meta.get(email, ''), 1: meta.get(key, '')}.get(k, v)
                break
        else:
            authors = ''
        urls = {i.split(', ')[0].lower(): i.split(', ')[-1] for i in meta.get('project_url', [])}
        return meta['name'], meta['version'], authors, meta.get(
            'summary', meta.get('description', '')
        ), urls.get('source', urls.get('repository', next(iter(urls.values()), '')))
    with suppress(OSError, KeyError), open(abspath(root) / 'pyproject.toml', 'rb') as f:
        meta = tomllib.load(f)['project']
        desc = meta.get('description', '')
        urls = {k.lower(): v for k, v in meta.get('urls', {}).items()}
        return meta['name'], meta['version'], ', '.join(
            f'{author.get("name", "")} <{author.get("email", "")}>'
            for author in meta.get('authors', meta.get('maintainers', []))
        ), desc, urls.get('source', urls.get('repository', next(iter(urls.values()), '')))
    return Path(__file__).stem, '0.0.0', 'UNKNOWN', '', ''


try:
    compiled = globals()['__compiled__']
    ONEFILE = compiled.onefile
    BASEDIR = abspath(compiled.containing_dir)  # onefile parent
    DATADIR = abspath(__file__).parent          # inside onefile
except Exception:
    ONEFILE = False
    BASEDIR = DATADIR = abspath(__file__).parent
POOLMAP = True
BUFSIZE = int(getattr(shutil, 'COPY_BUFSIZE', 1024 * 1024))
ICOFILE, CFGFILE = DATADIR / 'GSnap.png', BASEDIR / 'config.json'
WINDOWS, MACOSYS = platform.system() == 'Windows', platform.system() == 'Darwin'
PROJECT, VERSION, AUTHORS, DESCSTR, REPOURL = getmeta(DATADIR)
APPINFO = (PROJECT, f'v{VERSION}', f'by {AUTHORS}')


@functools.cache
def getlogger() -> logging.Logger:
    '''
    Rich output usually contains unicode thus requires UTF-8 IO encoding.
    On legacy windows or piped stdout/stderr, rich.console.Console will
    try to catch UnicodeError and suggest PYTHONIOENCODING=utf-8.
    Here we fix encoding without depending on environment variables.
    Also validate that nuitka compiled this program with python flag -u.
    '''
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, TextIOWrapper) and stream.encoding.lower() != 'utf-8':
            stream.reconfigure(encoding='utf-8', errors='replace')
        buffered = isinstance(getattr(stream, 'buffer', None), BufferedWriter)
        if ONEFILE and buffered:
            rprint(f'{stream.name.upper()}: {stream.buffer}', file=stream)
    logger = logging.getLogger(PROJECT)
    logger.propagate = False
    logger.setLevel('DEBUG')
    logger.handlers.clear()
    logger.addHandler(RichHandler(
        omit_repeated_times=False, show_path=False,
        markup=True, rich_tracebacks=True, tracebacks_show_locals=True,
        log_time_format=lambda dt: RichText(f'[{dt.strftime("%X.%f")[:-3]}]')  # HH:MM:SS.%3f
    ))
    return logger


logger = getlogger()


def truthy(it: typing.Iterable) -> typing.Iterable: return filter(None, it)


def load(path: str | Path) -> typing.Any:
    '''Deserialize data from file to a dict'''
    path = abspath(path)
    if path.suffix == '.json':
        with suppress(Exception), open(path, encoding='utf-8') as f:
            return json_repair.load(f) if json_repair else json.load(f)
    else:
        with suppress(Exception), (zstd.open if path.suffix == '.zstd' else open)(path, 'rb') as f:
            data = f.read()
            if data.startswith((b'{', b'[')) and data.endswith((b'}', b']')):
                return json.loads(data)
            return msgpack.unpackb(data)
    return {}


def dump(data: dict, path: str | Path) -> Path:
    '''Serialize data as a binary stream and write to file'''
    path = abspath(path)
    path.parent.mkdirp()
    if path.suffix == '.json':
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, default=str, ensure_ascii=False, indent=2)
    else:
        with (zstd.open if path.suffix == '.zstd' else open)(path, 'wb') as f:
            msgpack.pack(data, f, default=str)
    return path


@contextmanager
def tailf(path: str | Path, intv: float = 0.2) -> typing.Generator[Path, None, None]:
    '''Watch a file and print new lines like `tail -f`'''
    stop, trdy, path = threading.Event(), threading.Event(), abspath(path)
    stream, errors = sys.__stderr__ or sys.__stdout__ or StringIO(), []

    def close(f: TextIOWrapper | None) -> None:
        with suppress(Exception):
            f and f.close()

    def tprint(f: TextIOWrapper, b: str = '', o: bool = False) -> str:
        while not stop.is_set() and (chunk := f.read(BUFSIZE)):
            b += chunk
        for line in b.splitlines(True):
            if line[-1] not in '\n\r\x00\x0b\x0c\u2028':
                if not o:
                    return line
                line += '\n'
            rprint(f'{path}: {line}', end='', flush=True, file=stream)
        return ''

    def wrapper() -> None:
        try:
            f = open(path, encoding='utf-8', errors='replace')
            f.seek(0, os.SEEK_END)
            st = os.fstat(f.fileno())
            ino, size = st.st_ino, st.st_size
        except OSError as e:
            if not isinstance(e, FileNotFoundError):
                errors.append(e)
            f, ino, size = None, 0, 0
        data = ''
        trdy.set()
        try:
            while not stop.is_set():
                stop.wait(intv)
                try:
                    st = os.stat(path)
                except OSError:
                    st = None
                if f is None or st is None or st.st_ino != ino:
                    if f is not None:   # rotated
                        data = tprint(f, data, True)
                        f = close(f)
                    if st is None:      # deleted
                        continue
                    try:
                        f = open(path, encoding='utf-8', errors='replace')
                        f.seek(0, os.SEEK_END)
                        st = os.fstat(f.fileno())
                        ino, size = st.st_ino, st.st_size
                    except OSError as e:
                        logger.error(str(e), exc_info=e)
                        f = close(f)
                        continue
                if size > st.st_size:   # truncated
                    f.seek(0)
                    data = ''
                size = st.st_size
                data = tprint(f, data)
            f and tprint(f, data + f.read(), True)
        except Exception as e:
            if not isinstance(e, UnicodeDecodeError):
                logger.error(str(e), exc_info=e)
        finally:
            close(f)
    task = threading.Thread(target=wrapper, name=f'tailf:{path}', daemon=True)
    task.start()
    try:
        if not trdy.wait(3):
            raise TimeoutError(f'Failed to open {path}')
        if errors:
            raise errors[0]
        yield path
    finally:
        stop.set()
        task.is_alive() and task.join(max(intv * 4, 1))
        task.is_alive() and logger.error(f'Failed to stop {task.name}')


def pidof(target: str) -> int:
    '''Query the process id of program name or executable path (case ignored)'''
    target = abspath(target).name.lower()
    with suppress(psutil.NoSuchProcess, psutil.AccessDenied):
        for proc in psutil.process_iter(['name']):
            if target in proc.info['name'].lower():
                return proc.pid
    return 0


def where(path: str, name: str, default: str = '') -> str:
    '''
    Query the install location of a software from Windows Registry.

    Args:
        path (str): registry folder (hkey and subkey)
        name (str): registry value to query
        default (str, optional): fallback value if path or name not found (default: '')

    Returns:
        str: path install location (must be a folder) or default value
    '''
    if winreg is None:
        return default
    for prefix, hkey in itertools.product(
        ('Software', 'Software\\WOW6432Node'),
        (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE)
    ):
        with suppress(Exception), winreg.OpenKey(hkey, f'{prefix}\\{path}') as ctx:
            val = abspath(winreg.QueryValueEx(ctx, name)[0])
            if val.is_dir():
                return str(val)
    return default


def isgui(path: str | Path = sys.argv[0]) -> bool | None:
    '''Parse PE header and check if executable is GUI subsystem program'''
    with suppress(Exception), open(abspath(path), 'rb') as f:
        f.seek(0x3C)                                                # Skip DOS Stub (60)
        offset = struct.unpack('<I', f.read(4))[0]
        f.seek(offset)
        assert f.read(4) == b'PE\x00\x00'
        f.seek(offset + 0x18)                                       # Skip signature (4) + COFF (20)
        assert struct.unpack('<H', f.read(2))[0] in [0x10B, 0x20B]  # PE32 & PE32+
        f.seek(offset + 0x18 + 0x44)                                # Subsystem
        return struct.unpack('<H', f.read(2))[0] == 2


def console(show: bool, title: str = '') -> bool:
    '''
    Manage console for Windows GUI/CUI subsystem programs.

    Args:
        show (bool): whether to show the console window
        title (str, optional): set title of console window if show is True

    Returns:
        bool: success or failed

    Notes:
        This function overrides the nuitka --windows-console-mode=<MODE> behavior.

        +---------+--------------+--------------------------+
        | MODE    | SHOW = False | SHOW = True              |
        +---------+--------------+--------------------------+
        | force   | hide window  | do nothing               |
        | hide    | do nothing   | show window              |
        | disable | do nothing   | Attach + Alloc + freopen |
        | attach  | it depends*  | Alloc + freopen          |
        +---------+--------------+--------------------------+

        * hide window if parent process has a console (e.g. PowerShell / CMD)
          do nothing if program is started by double-clicking (no console window)

        Use `dumpbin.exe /headers <program>` or `isgui(<program>)` to check exe mode:
            2 subsystem => Windows GUI
            3 subsystem => Windows CUI
    '''
    if not WINDOWS:
        return True
    user32, kernel32 = ctypes.windll.user32, ctypes.windll.kernel32
    hwnd = kernel32.GetConsoleWindow()
    if not show:
        if hwnd and user32.ShowWindow(hwnd, 0):     # SW_HIDE
            atexit.register(lambda h: user32.IsWindow(h) and user32.ShowWindow(h, 1), hwnd)
        return True
    if hwnd:
        user32.ShowWindow(hwnd, 1)                  # SW_SHOW
        title and kernel32.SetConsoleTitleW(title)
        if sys.stdout and sys.stdout.isatty():
            return True
    elif not kernel32.AttachConsole(-1):            # ATTACH_PARENT_PROCESS
        if not kernel32.AllocConsole():
            return False
    try:
        for fd in (0, 1, 2):
            with suppress(OSError):
                os.close(fd)
        sys.stdin = open('CONIN$', encoding='utf-8')
        sys.stdout = open('CONOUT$', 'w', encoding='utf-8')
        sys.stderr = open('CONOUT$', 'w', encoding='utf-8')
        kernel32.SetConsoleCP(65001)                # UTF-8
        kernel32.SetConsoleOutputCP(65001)          # UTF-8
        title and kernel32.SetConsoleTitleW(title)
        return True
    except Exception:
        return False


def lprint(it: typing.Iterable) -> None:
    '''Consume and print each elements of the iterable'''
    deque(map(rprint, it), maxlen=0)


def browse(path: str | Path | None = None, start: bool = False) -> None:
    '''
    View directory or select file in explorer or open path link.

    Args:
        path (str or Path, optional): path to the folder or file
        start (bool, optional): whether to open specified path (default: False)

    Notes:
        If start is False, view folder or file in system explorer.
        If start is True and path is file, open with default system applications.
        For example, webbrowser for .html files, notepad for .txt files, etc.
    '''
    if path is None or not (path := abspath(path)).exists():
        return
    if WINDOWS:
        if start:
            os.startfile(path.as_uri())
        elif path.is_file():
            exec_result('explorer', '/select,', str(path).replace('/', os.sep))
        elif path.is_dir():
            exec_result('explorer', '/root,', str(path).replace('/', os.sep))
    elif MACOSYS:
        exec_result('open', '' if start else '-R', path)
    elif xdg := shutil.which('xdg-open'):
        exec_result(xdg, path if start else path.parent)
    elif gnome := shutil.which('gnome-open'):
        exec_result(gnome, path if start else path.parent)


def capture(pid: int | str) -> Image.Image | None:
    '''Take screenshot of the specified prorgam id or name'''
    search = pidof(pid) if isinstance(pid, str) else pid
    if not WINDOWS:
        bbox = None
        if xdotool := shutil.which('xdotool'):
            for wid in re.findall(r'\d+', exec_result(
                xdotool, 'search', *(['--pid', pid] if isinstance(pid, str) else [pid])
            )):
                with suppress(OSError, ValueError):
                    return ImageGrab.grab(window=int(wid))
                geo = dict(re.findall(r'(\w+)=(\d+)', exec_result(
                    xdotool, 'getwindowgeometry', '--shell', wid
                )))
                with suppress(KeyError, ValueError):
                    x, y, w, h = [int(geo[k]) for k in ('X', 'Y', 'WIDTH', 'HEIGHT')]
                    bbox = (x, y, x + w, y + h)
                    break
        return ImageGrab.grab(bbox=bbox, all_screens=True)
    hwnds: dict[int, tuple[int, tuple[int, int, int, int]]] = {}
    user32, gdi32, wtypes = ctypes.windll.user32, ctypes.windll.gdi32, ctypes.wintypes

    @ctypes.WINFUNCTYPE(wtypes.BOOL, wtypes.HWND, wtypes.LPARAM)
    def callback(hwnd, _) -> bool:
        pid, rect = wtypes.DWORD(), wtypes.RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(rect))
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        xyxy = x1, y1, x2, y2 = (rect.left, rect.top, rect.right, rect.bottom)
        valid = user32.IsWindowVisible(hwnd) and (x2 - x1) > 1 and (y2 - y1) > 1
        if pid.value == search and valid:
            hwnds[hwnd] = (pid.value, xyxy)
        return True
    awareness()
    user32.EnumWindows(callback, 0)
    if not hwnds:
        return

    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [
            ('biSize', wtypes.DWORD),
            ('biWidth', wtypes.LONG),
            ('biHeight', wtypes.LONG),
            ('biPlanes', wtypes.WORD),
            ('biBitCount', wtypes.WORD),
            ('biCompression', wtypes.DWORD),
            ('biSizeImage', wtypes.DWORD),
            ('biXPelsPerMeter', wtypes.LONG),
            ('biYPelsPerMeter', wtypes.LONG),
            ('biClrUsed', wtypes.DWORD),
            ('biClrImportant', wtypes.DWORD),
        ]
    hwnd, (pid, bbox) = next(iter(hwnds.items()))
    size = (bbox[2] - bbox[0], bbox[3] - bbox[1])
    dch = user32.GetWindowDC(hwnd)
    mem = gdi32.CreateCompatibleDC(dch)
    ptr = ctypes.c_void_p()
    hdr = BITMAPINFOHEADER(ctypes.sizeof(BITMAPINFOHEADER), size[0], -size[1], 1, 32, 0)
    obj = gdi32.CreateDIBSection(mem, ctypes.byref(hdr), 0, ctypes.byref(ptr), None, 0)
    gdi32.SelectObject(mem, obj)
    user32.PrintWindow(hwnd, mem, 2)
    buf = ctypes.string_at(ptr.value, size[0] * size[1] * 4) if ptr.value else b''
    img = Image.frombuffer('RGB', size, buf, 'raw', 'BGRX', 0, 1)
    gdi32.DeleteObject(obj)
    gdi32.DeleteDC(mem)
    user32.ReleaseDC(hwnd, dch)
    return img


def relpath(path: str | Path, other: str | Path = BASEDIR) -> Path:
    '''Safe relative path to default BASEDIR'''
    path = abspath(path)
    with suppress(ValueError):
        return path.relative_to(abspath(other), walk_up=True)
    return path


@contextmanager
def poolmap(
    ntask: int | typing.Iterable = -1
) -> typing.Generator[typing.Callable[..., typing.Iterator | list], None, None]:
    '''Run tasks in parallel with ThreadPoolExecutor'''
    if not isinstance(ntask, int):
        ntask = len(ntask) if isinstance(ntask, typing.Sized) else -1
    if POOLMAP and (ntask < 0 or ntask > (os.cpu_count() or 8)):
        e = ThreadPoolExecutor(thread_name_prefix='poolmap')
        m = e.map
    elif not ntask:
        e, m = None, lambda *a, **k: list()
    else:
        e, m = None, lambda *a, **k: list(map(*a))
    try:
        yield m
    finally:
        e and e.shutdown()


@contextmanager
def redirect(path: str | Path | None, stderr: bool = True, tee: bool = False) -> typing.Generator:
    '''Temporary IO stream redirection to a file'''
    if not path:
        yield
        return
    path = abspath(path).touchp()
    origin = (sys.stdout, sys.stderr)
    try:
        sys.stdout = open(path, 'w', buffering=1, encoding='utf-8')
        sys.stderr = sys.stdout if stderr else origin[1]
        if tee:
            with tailf(path):
                yield
        else:
            yield
    finally:
        if sys.stdout != origin[0]:
            sys.stdout.close()
        sys.stdout, sys.stderr = origin


def strftime(dt: datetime | int | float | None = None, fmt: str = '%F %X') -> str:
    '''Convert datetime or seconds since epoch to formatted string'''
    if isinstance(dt, (int, float)):
        if not math.isfinite(dt):
            dt = time.time()
        while dt >= 1e11:   # ms/us/ns -> s
            dt /= 1e3
        dt = datetime.fromtimestamp(dt)
    elif not isinstance(dt, datetime):
        dt = datetime.now()
    return dt.strftime(fmt)


def awareness() -> bool | None:
    '''Enable process DPI awareness on Windows and return True if success'''
    if not WINDOWS:
        return False
    with suppress(Exception):       # Win10 1607+
        val = ctypes.c_void_p(-4)   # DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2
        return ctypes.windll.user32.SetProcessDpiAwarenessContext(val) == 1
    with suppress(Exception):       # Win8.1+
        val = 2                     # PROCESS_PER_MONITOR_DPI_AWARE
        return ctypes.windll.shcore.SetProcessDpiAwareness(val) == 0
    with suppress(Exception):       # Win7/Vista
        return ctypes.windll.user32.SetProcessDPIAware() == 1


class SoundContext:
    @classmethod
    @functools.cache
    def singleton(cls) -> 'SoundContext': return cls()

    def __init__(self):
        self._proc: subprocess.Popen | None = None
        self._lock = threading.Lock()
        plays: list[typing.Callable[[str | Path], subprocess.Popen | None]] = []
        beeps: list[typing.Callable[[int, int], str | None]] = []
        if winsound:                                                    # Windows
            plays.append(lambda s, w=winsound: w.PlaySound(str(s), w.SND_ASYNC | w.SND_FILENAME))
            beeps.append(lambda f, d, w=winsound: w.Beep(f, d))
        if ffplay := shutil.which('ffplay'):                            # ffmpeg
            plays.append(lambda s: exec_command(ffplay, '-nodisp', '-autoexit', s))
        if paplay := shutil.which('paplay'):                            # Linux PulseAudio
            plays.append(lambda s: exec_command(paplay, s))
        if aplay := shutil.which('aplay'):                              # Linux ALSA
            plays.append(lambda s: exec_command(aplay, '-q', s))
        if mbeep := shutil.which('mbeep'):                              # Linux/MacOS mbeep
            beeps.append(lambda f, d: exec_result(mbeep, '-f', f, '-t', d))
        if play := shutil.which('play'):                                # Linux/MacOS sox
            beeps.append(lambda f, d: exec_result(
                play, '-q', '-n', '-c', '1', 'synth', d / 1000, 'sine', f
            ))
        if afplay := shutil.which('afplay'):                            # MacOS
            plays.append(lambda s: exec_command(afplay, s))
            beeps.append(lambda *_: exec_result(afplay, '/System/Library/Sounds/Glass.aiff'))
        if beep := shutil.which('beep'):                                # Linux beep
            beeps.append(lambda f, d: exec_result(beep, '-f', f, '-l', d))
        if sys.stdout.isatty():
            beeps.append(lambda *_: print('\a', end='', flush=True))    # terminal bell
        self._plays, self._beeps = plays, beeps

    def play(self, snd: str | Path) -> None:
        '''Play wav file or sound alias'''
        with self._lock:
            if self._proc and self._proc.poll() is None:
                self._proc.terminate()
            self._proc = None
        for play in self._plays:
            with suppress(OSError, subprocess.SubprocessError), self._lock:
                self._proc = play(snd)
                break

    def beep(self, freq: int, dtms: int) -> None:
        '''Beep at specified frequency for specified duration'''
        for beep in self._beeps:
            with suppress(OSError, subprocess.SubprocessError):
                beep(freq, dtms)
                break


def play_sound(snd: int | float | str | Path = 0, dtms: int = 300) -> None:
    '''Play wav file or sound alias or beep at specified frequency'''
    ctx = SoundContext.singleton()
    if isinstance(snd, (int, float)):
        if isinstance(snd, int) and snd > 0 and snd < 89:       # MIDI Note
            freq = 440 * pow(2, (snd - 69) / 12)                # to frequency
        else:
            freq = snd
        if dtms <= 0:
            return logger.error('Duration must be positive number')
        if snd <= 0:
            return logger.error('Frequency must be positive')
        if winsound and (freq < 37 or freq > 32767):
            return logger.error('Frequency must be in [37 ~ 32767]')
        return ctx.beep(int(freq), int(dtms))
    path = abspath(str(snd))
    if isinstance(snd, str) and winsound:
        if snd.lower().startswith('mb_') and hasattr(winsound, snd.upper()):
            return winsound.MessageBeep(getattr(winsound, snd.upper()))
        if snd.startswith('System'):
            return winsound.PlaySound(snd, winsound.SND_ASYNC | winsound.SND_ALIAS)
        if not path.is_file():
            return winsound.PlaySound(snd, winsound.SND_ASYNC | winsound.SND_APPLICATION)
    path.is_file() and ctx.play(path)


def size_format(size: int | float, sep: str = ' ', dem: int = 2, exp: int = 1024) -> str:
    '''Convert size in bytes to human-readable string'''
    for unit in ' KMGT':
        if size < exp:
            return f'{size:.{dem * (unit != " ")}f}{sep}{unit}B'
        size /= exp
    return f'{size:.{dem}f}{sep}PB'


def tree_stat(
    root: str | Path, init: float = 0, attr: str = 'mtime',
    func: typing.Callable[[float, float], float] = max, **k
) -> float:
    '''Recursively get the attribute from stat result under the tree'''
    if not attr.startswith('st_'):
        attr = 'st_' + attr
    for _, stat in walk_filter(root, **k, stat=True):
        init = func(init, getattr(stat, attr))
    return init


def tree_files(root: str | Path, level: int = -1, unpack: bool = False) -> typing.Iterator[str]:
    '''List files like `ls -lh` + `tree -Dh` with case-folded, dir-first and deep-first.'''
    try:
        path = abspath(root)
        st = path.stat()
    except OSError:
        return

    def isdir(s: Path | os.DirEntry) -> tuple[bool | dict, str]:
        isdir = s.is_dir() if isinstance(s, Path) else s.is_dir(follow_symlinks=False)
        path = str(s) if isinstance(s, Path) else s.path
        if not unpack or isdir:
            return isdir, path
        tree, recs, mtime = {}, {}, s.stat().st_mtime
        if zipfile.is_zipfile(path):
            with PZipFile(path) as zf:
                recs = zf.filelist
        elif tarfile.is_tarfile(path):
            with tarfile.open(path) as tf:
                recs = tf.getmembers()
        for rec in recs:
            node, name = tree, getattr(rec, 'name', getattr(rec, 'filename', ''))
            for part in truthy(name.split('/')):
                node = node.setdefault(part, {'': [0o40755, 0, mtime, True, part]})
            name = name.casefold()
            if isinstance(rec, zipfile.ZipInfo):
                mtime = datetime(*rec.date_time).timestamp()
                node[''] = [rec.external_attr >> 16, rec.file_size, mtime, not rec.is_dir(), name]
            elif isinstance(rec, tarfile.TarInfo):
                node[''] = [(rec.mode or 0) & 0x7FFF, rec.size, rec.mtime, not rec.isdir(), name]
        return (tree.get('.', tree) if len(tree) == 1 else tree), path

    stack = deque([(path.name, st.st_mode, st.st_size, st.st_mtime, *isdir(path), '', 1, 0)])
    while stack:
        name, mode, size, mtime, ctx, path, prefix, last, depth = stack.pop()
        conn = ('└── ' if last else '├── ') if depth else ''
        yield f'{filemode(mode)} {size_format(size):>9s} {strftime(mtime)} {prefix}{conn}{name}'
        if not ctx or depth >= level >= 0:
            continue
        prefix, depth = prefix + ('    ' if last else '│   ') if depth else '', depth + 1
        if isinstance(ctx, dict):
            for i, p in enumerate(sorted(truthy(ctx), key=lambda p: ctx[p][''][-2:], reverse=True)):
                stack.append((p, *ctx[p][''][:3], ctx[p], '', prefix, not i, depth))
            continue
        with suppress(OSError), os.scandir(path) as it:
            for i, e in enumerate(
                sorted(it, key=lambda e: (not e.is_dir(), e.name.casefold()), reverse=True)
            ):
                st = e.stat()
                stack.append((
                    e.name, st.st_mode, st.st_size, st.st_mtime, *isdir(e), prefix, not i, depth
                ))


def exec_command(*a, **k) -> subprocess.Popen:
    '''Execute command and return the unstopped process'''
    kw: dict[str, typing.Any] = {
        'text': True, 'encoding': 'utf-8',
        'stdout': subprocess.PIPE, 'stderr': subprocess.STDOUT, **k
    }
    return subprocess.Popen(list(map(str, a)), **kw)


def exec_result(*a, timeout: int | None = None, **k) -> str:
    '''Execute command and wait and return its output'''
    with exec_command(*a, **k) as proc:
        try:
            return proc.communicate(timeout=timeout)[0].strip()
        except (KeyboardInterrupt, subprocess.TimeoutExpired):
            return ''
        finally:
            proc.kill()


def line_buffer(*cmd, check: bool = True, force: bool = True, **k) -> typing.Iterator[str]:
    '''Execute command and force stdout to be line buffered using PTY'''
    tpl = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
    k.setdefault('bufsize', 1)
    if force and pty is not None:                           # posix pty
        mfd, sfd = pty.openpty()
        k.update(stdout=sfd, pass_fds=[sfd])
        with exec_command(*cmd, **k) as proc, os.fdopen(mfd, buffering=1, encoding='utf-8') as fobj:
            os.close(sfd)
            try:
                yield from truthy(map(lambda t: tpl.sub('', t.rstrip()), fobj))
            except OSError as e:
                if e.errno != 5:                            # EIO is treated as EOF
                    raise
    else:
        if not force:
            pass
        elif WINDOWS:                                       # winpty or conpty
            if git := shutil.which('git'):
                winpty = abspath(f'{git}/../../usr/bin/winpty.exe')
            else:
                winpty = Path(shutil.which('winpty') or '')
            if winpty.is_file():
                cmd = [winpty, '-Xallow-non-tty', *cmd]
        elif script := shutil.which('script'):              # bsdutils
            cmd = [script, '-q', '-E', 'never', '-c', ' '.join(cmd), '/dev/null']
        elif stdbuf := shutil.which('stdbuf'):              # coreutils
            cmd = [stdbuf, '-oL', *cmd]
        with exec_command(*cmd, **k) as proc:
            yield from truthy(map(lambda t: tpl.sub('', t.rstrip()), proc.stdout or []))
    if (rc := proc.poll()) and check:
        raise subprocess.CalledProcessError(rc, proc.args)


if typing.TYPE_CHECKING:
    @typing.overload
    def walk_filter(
        root: str | Path, incs: str = '', excs: str = '', stat: typing.Literal[False] = ...
    ) -> typing.Iterator[Path]: ...

    @typing.overload
    def walk_filter(
        root: str | Path, incs: str = '', excs: str = '', stat: typing.Literal[True] = ...
    ) -> typing.Iterator[tuple[Path, os.stat_result]]: ...


def walk_filter(
    root: str | Path, incs: str = '', excs: str = '', stat: bool = False
) -> typing.Iterator[Path | tuple[Path, os.stat_result]]:
    '''Glob files recursively and filter and yield Path'''
    itpl = '|'.join(map(fnmatch.translate, truthy(set(incs.split(';')))))
    etpl = '|'.join(map(fnmatch.translate, truthy(set(excs.split(';')))))
    inc = re.compile(itpl, re.IGNORECASE).match if itpl else lambda n: True
    exc = re.compile(etpl, re.IGNORECASE).match if etpl else lambda n: False
    path = abspath(root)
    if path.is_file():
        if inc(path.name) and not exc(path.name):
            yield (path, path.stat()) if stat else path
        return
    if not path.is_dir():
        return
    # Method A
    #  for root, dirs, files in os.walk(path):
    #      dirs[:] = [d for d in dirs if not exc(d)]
    #      yield from (Path(root + '/' + fn) for fn in files if inc(fn) and not exc(fn))
    # Method B (faster)
    stack = deque([str(path)])
    while stack:
        with suppress(OSError), os.scandir(stack.pop()) as it:
            for e in it:
                if e.is_file(follow_symlinks=False) and inc(e.name) and not exc(e.name):
                    yield (Path(e.path), e.stat()) if stat else Path(e.path)
                elif e.is_dir(follow_symlinks=False) and not exc(e.name):
                    stack.append(e.path)


def cached_property(func: typing.Callable) -> functools.cached_property:
    wrapper = functools.cached_property(func)
    return wrapper if typing.TYPE_CHECKING else functools.wraps(func)(wrapper)


class PIDFile:
    '''Write current process id to a file and enforce singleton'''
    READONLY = -1       # lock then unlock
    MULTIPLE = 0        # try to lock and write
    SINGLETON = 1       # lock then write or die

    if msvcrt:
        def _lock(s, m=msvcrt): (os.lseek(s._fd, 0, os.SEEK_SET), m.locking(s._fd, m.LK_NBLCK, 1))
        def _unlock(s, m=msvcrt): (os.lseek(s._fd, 0, os.SEEK_SET), m.locking(s._fd, m.LK_UNLCK, 1))
    elif fcntl:
        def _lock(s, m=fcntl): m.flock(s._fd, m.LOCK_EX | m.LOCK_NB)
        def _unlock(s, m=fcntl): m.flock(s._fd, m.LOCK_UN)
    else:
        _lock = _unlock = None

    def __init__(self, path: str | Path | None, mode: int = SINGLETON, error: bool = True):
        self._fd, self._mode = -1, mode if mode == self.READONLY else int(bool(mode))
        self._pid, self.path, self.owner = os.getpid(), None, 0
        if self._lock is None:
            if error:
                raise RuntimeError('No suitable lock mechanism')
            else:
                logger.error('No suitable lock mechanism')
        for p in self._find(None if path is None else abspath(path)):
            with suppress(OSError):
                self._fd, self.path = self._open(p), p
                break
        else:
            if error:
                raise OSError('No suitable path for PID file')
            if self._mode != self.READONLY:
                logger.error('No suitable path for PID file')

    def _find(self, path: Path | None, name: str = f'{PROJECT}.pid') -> typing.Iterator[Path]:
        if path is not None:
            if not path.exists():
                path.parent.mkdirp()
            elif path.is_dir():
                path /= name
            yield path
            return
        if 'PROGRAMDATA' in os.environ:
            yield abspath(os.environ['PROGRAMDATA']) / name
        if 'LOCALAPPDATA' in os.environ:
            yield abspath(os.environ['LOCALAPPDATA']) / name
        yield Path(tempfile.gettempdir()) / name

    def _open(self, path: Path, mode: int = 0o666) -> int:
        if self._mode == self.READONLY:
            return os.open(path, os.O_CREAT | os.O_RDONLY, mode)
        flags = os.O_CREAT | os.O_RDWR | getattr(os, 'O_CLOEXEC', 0) | getattr(os, 'O_NOINHERIT', 0)
        fd = os.open(path, flags, mode)
        try:
            if (st := os.fstat(fd)).st_size < 2:
                os.ftruncate(fd, 2)             # newly created, allocate at least 2 bytes
            if (st.st_mode & mode) != mode:
                os.fchmod(fd, mode) if hasattr(os, 'fchmod') else os.chmod(path, mode)
        except OSError:
            os.close(fd)
            raise
        return fd

    def _read(self) -> int:
        with suppress(OSError, ValueError):
            os.lseek(self._fd, 1, os.SEEK_SET)  # skip first byte for lock
            return int(os.read(self._fd, 64).decode('ascii', 'replace').strip())
        return 0

    owned = property(lambda self: self.owner == self._pid)
    opened = property(lambda self: self._fd != -1 and self._lock is not None)

    def close(self, *_, clean: bool | None = None) -> None:
        auto = self._mode > 0 and self.owned
        if self._fd != -1:
            if auto:
                with suppress(OSError):
                    os.ftruncate(self._fd, 2)
                    os.lseek(self._fd, 1, os.SEEK_SET)
                    os.write(self._fd, b'0')
            os.close(self._fd)                  # unlocked
            self._fd = -1
        if self.path and (auto if clean is None else clean):
            with suppress(OSError):
                self.path.unlink(missing_ok=True)

    def lock(self, timeout: float = 1, interval: float = 0.1) -> bool:
        end = time.monotonic() + timeout
        while self.opened:
            with suppress(OSError):
                self._lock()                    # ty: ignore[not-callable]
                self.owner = self._pid
                return True
            if time.monotonic() >= end:
                break
            time.sleep(interval)
        self.owner = self._read() if self.opened else 0
        return False

    def unlock(self) -> None:
        if self.opened:
            with suppress(OSError):
                self._unlock()                  # ty: ignore[not-callable]
        self.owner = 0

    def __repr__(self) -> str:
        if self._mode == self.READONLY and not self.owned:
            self.owner = self._read()
        msg = 'locked' if self.owned else (f'PID {self.owner}' if self.owner else 'unlocked')
        return f'<{self.__class__.__name__} at {self.path} {msg}>'

    def __enter__(self) -> typing.Self:
        if self._fd < 0 and self.path:          # reopened
            try:
                self._fd = self._open(self.path)
            except OSError:
                if self._mode > 0:
                    raise
        if not self.opened:
            return self
        if not self.lock(0):                    # non blocking
            if self._mode > 0:
                raise RuntimeError(f'Already running: PID {self.owner}')
            logger.warning(f'Already running: PID {self.owner}')
        elif self._mode == self.READONLY:
            self.unlock()
        else:
            os.ftruncate(self._fd, 2)           # clear old pid
            os.lseek(self._fd, 1, os.SEEK_SET)
            os.write(self._fd, str(self._pid).encode('ascii'))
            with suppress(OSError):
                os.fsync(self._fd)              # flush new pid
        return self

    __exit__ = __del__ = close


class IPCEvent:
    '''Use Windows-Event or POSIX-Signal for inter-process event.'''
    _k32: ctypes.CDLL | None = None

    def __init__(self, name: str = PROJECT.lower()):
        if IPCEvent._k32 is None and WINDOWS:
            IPCEvent._k32 = ctypes.WinDLL('kernel32', use_last_error=True)
        if not name.startswith(('Global\\', 'Local\\')) and '\\' in name:
            name = hashlib.md5(name.encode()).hexdigest()[:8]
        self.name = name

    def wait(self, tout: float | None = None) -> bool:
        evt, hdlr, backup = threading.Event(), None, {}
        def handler(s, _): (evt.set(), logger.info(f'Received {signal.strsignal(s)}'))
        try:
            if not WINDOWS:
                for signum in {signal.SIGINT, signal.SIGABRT} & signal.valid_signals():
                    backup[signum] = signal.signal(signum, handler)
            elif self._k32 is None:
                return False
            elif not (hdlr := self._k32.CreateEventW(None, True, False, self.name)):
                logger.error(f'CreateEventW failed: {ctypes.get_last_error()}')
                for signum in {signal.SIGINT, signal.SIGBREAK} & signal.valid_signals():
                    backup[signum] = signal.signal(signum, handler)
            elif not (rc := self._k32.WaitForSingleObject(hdlr, int(tout * 1000) if tout else 0xFFFFFFFF)):
                self._k32.ResetEvent(hdlr)   # WAIT_OBJECT_0
                evt.set()
            elif rc == 0x102:               # WAIT_TIMEOUT
                return False
            return evt.wait(tout)
        finally:
            for signum, handler in backup.items():
                signal.signal(signum, handler)
            if WINDOWS and self._k32 and hdlr:
                self._k32.CloseHandle(hdlr)

    def send(self, pid: int, stop: bool = False) -> None:
        if self._k32 is None:
            if not WINDOWS:
                os.kill(pid, signal.SIGINT)
            return
        if not (hdlr := self._k32.OpenEventW(0x02, False, self.name)):  # nobody waiting
            logger.warning(f'OpenEventW failed: {ctypes.get_last_error()}')
        else:
            try:
                return self._k32.SetEvent(hdlr) and None or None
            except Exception:
                logger.error(f'SetEvent failed: {ctypes.get_last_error()}')
            finally:
                self._k32.CloseHandle(hdlr)
        try:
            os.kill(pid, signal.CTRL_C_EVENT)
        except (AttributeError, OSError, SystemError) as e:
            if isinstance(e, SystemError):
                logger.error(str(e), exc_info=e)
            stop and os.kill(pid, signal.SIGTERM)


class PZipFile(zipfile.ZipFile):
    '''
    Patching on zipfile.ZipFile and zipfile._ZipWriteFile to add support for
    parallel compression and serial writing of pre-compressed data.
    '''
    class _EmptyCompressor:
        def compress(self, data: bytes) -> bytes: return data
        def flush(self) -> bytes: return b''
    _empty = _EmptyCompressor()

    def writefile(self, zinfo: zipfile.ZipInfo, obj: str | Path | bytes | typing.BinaryIO) -> None:
        level = getattr(zinfo, '_compresslevel', self.compresslevel)
        if zinfo.compress_type == zipfile.ZIP_DEFLATED:
            if level is None:
                level = zlib.Z_DEFAULT_COMPRESSION
            comp = zlib.compressobj(level, zlib.DEFLATED, -15)
        elif zinfo.compress_type == zipfile.ZIP_BZIP2:
            comp = bz2.BZ2Compressor(level) if level is not None else bz2.BZ2Compressor()
        elif zinfo.compress_type == zipfile.ZIP_LZMA:
            comp = lzma.LZMACompressor()
        else:
            comp = self._empty
        data, crc, size, stream = b'', 0, 0, None
        if isinstance(obj, bytes):
            crc = zlib.crc32(obj)
            size = len(obj)
            data = comp.compress(obj)
        elif isinstance(obj, (str, Path)):
            stream = open(obj, 'rb')
        else:
            stream = obj
        if hasattr(stream, 'read'):
            while buf := stream.read(BUFSIZE):
                crc = zlib.crc32(buf, crc)
                size += len(buf)
                data += comp.compress(buf)
            stream != obj and stream.close()
        data += comp.flush()
        with self._lock, self.open(zinfo, mode='w') as fout:    # ty: ignore[missing-attribute]
            setattr(fout, '_compressor', self._empty)           # skip compression
            fout.write(data)
            setattr(fout, '_crc', crc)                          # fix crc and size
            setattr(fout, '_file_size', size)


class IOMixin:
    __excludes__ = ()
    if typing.TYPE_CHECKING:
        __dataclass_fields__: typing.ClassVar[dict[str, dataclasses.Field[typing.Any]]] = {}

    @cached_property
    def __aliases__(self) -> dict:
        return {
            field.metadata['alias']: field.name
            for field in dataclasses.fields(self)
            if 'alias' in field.metadata
        }

    def __getattr__(self, key: str) -> typing.Any:
        if key in self.__aliases__:
            return getattr(self, self.__aliases__[key])
        raise AttributeError(f'Config has no attribute {key}')

    def __setattr__(self, key: str, val: typing.Any) -> None:
        if key in self.__aliases__:
            key = self.__aliases__[key]
        for field in dataclasses.fields(self):
            if field.name != key:
                continue
            if callable(field.type):                    # one specific data type
                val = field.type(val)
            if 'ge' in field.metadata and isinstance(val, (int, float)):
                val = max(field.metadata['ge'], val)
            if 'le' in field.metadata and isinstance(val, (int, float)):
                val = min(field.metadata['le'], val)
        super().__setattr__(key, val)

    def asdict(self, exclude: bool = True) -> dict:
        if not exclude:
            return dataclasses.asdict(self)
        return {k: v for k, v in dataclasses.asdict(self).items() if k not in self.__excludes__}

    def dump(self, path: Path) -> Path: return dump(self.asdict(), path)

    @classmethod
    def load(cls, path: Path) -> typing.Self:
        fields = {f.name for f in dataclasses.fields(cls)}
        data = {k: v for k, v in load(path).items() if k in fields}
        if 'path' in fields:
            data.setdefault('path', path)
        return cls(**data)


@dataclasses.dataclass
class SnapConfig(IOMixin):
    path: Path   = dataclasses.field(default_factory=Path)
    __excludes__ = ('path')

    @staticmethod
    def _field[T](name: str, default: T, **k) -> T:
        return dataclasses.field(default=default, metadata={'alias': name, **k})

    watchdog_enabled: bool = _field('watch', False)
    watchdog_seconds: int  = _field('wintv', 30, ge=1)
    schedule_enabled: bool = _field('sched', True)
    schedule_seconds: int  = _field('sintv', 10 * 60, ge=1)
    http_server_port: int  = _field('port', 9999, le=65535)
    preview_filepath: str  = _field('pimg', '')
    includes_pattern: str  = _field('incs', '')         # join patterns with colon `;`
    excludes_pattern: str  = _field('excs', '')
    source_directory: Path = _field('sdir', BASEDIR)
    backup_directory: Path = _field('bdir', BASEDIR.parent / 'snapshots')
    backup_max_count: int  = _field('bcnt', 50, ge=1)
    syncwith_process: str  = _field('proc', '')
    sound_of_success: str  = _field('succ', 'SystemDefault')
    sound_of_failure: str  = _field('fail', 'SystemHand')
    hotkey_of_create: str  = _field('knew', 'ctrl+alt+n')
    hotkey_of_toggle: str  = _field('ktog', 'ctrl+alt+t')
    hotkey_of_delete: str  = _field('kdel', 'ctrl+alt+d')
    exit_system_tray: bool = _field('tray', True)
    compress_storage: bool = _field('comp', True)
    current_language: str  = _field('lang', 'en')


@dataclasses.dataclass
class SnapRecord(IOMixin):
    '''
    Layout of tree:
    {
        "folder": {
            "subfolder": {
                "file": ["blob", rsize, mtime],         # ver 1
                "file": [hval, mtime, rsize, dsize],    # ver 2
                ...
            },
            ...
        },
        ...
    }
    '''

    class Type(enum.StrEnum):
        WATCH = 'watch'
        SCHED = 'sched'
        HOTKEY = 'hotkey'
        MANUAL = 'manual'

    type: Type                                          # how the snapshot created
    sdir: Path                                          # source directory
    hdir: Path                                          # blob directory
    size: int                = 0                        # total size of dst files
    sraw: int                = 0                        # total size of raw files (added in ver 2)
    fcnt: int                = 0                        # number of files in tree
    name: str                = ''                       # custom name of snapshot
    time: float              = dataclasses.field(default_factory=time.time)
    tree: dict               = dataclasses.field(repr=False, compare=False, default_factory=dict)
    view: Image.Image | None = dataclasses.field(repr=False, compare=False, default=None)
    path: Path               = dataclasses.field(default_factory=Path)
    __excludes__             = ('view', 'path')

    def __getitem__(self, key: str) -> dict | list[int]:
        node = self.tree
        try:
            for part in truthy(str(key).split('/')):
                node = node[part]
        except Exception:
            raise KeyError(f'No file {key}') from None
        return node

    def __iter__(self) -> typing.Iterator[tuple[str, list[int]]]:
        stack = deque([(iter(self.tree.items()), '')])
        while stack:
            it, base = stack[-1]
            try:
                part, node = next(it)
            except StopIteration:
                stack.pop()
                continue
            rel = base + ('/' if base else '') + part
            if isinstance(node, dict):
                stack.append((iter(node.items()), rel))
            else:
                yield rel, node

    @cached_property
    def flat(self) -> dict[str, list]:
        '''{ "folder/subfolder/file": [Path("/path/to/blob"), mtime, rsize, dsize], ... }'''
        hdir = str(self.hdir) + '/'                     # do NOT use Path.__truediv__ which is slow
        return {rel: [
            Path(hdir + f'{node[0]:016x}{".zstd" if node[3] < node[2] else ''}')
        ] + node[1:] for rel, node in self}

    @cached_property
    def dirs(self) -> dict[str, list]:
        '''{ "folder/subfolder": [nfile, max_mtime, total_rsize, total_dsize], ... }'''
        # cache = {}
        # for rel, (_, mtime, rsize, dsize) in self:
        #     idx = rel.find('/')
        #     while idx >= 0:
        #         parent, idx = rel[:idx], rel.find('/', idx + 1)
        #         if parent not in cache:
        #             cache[parent] = [0, 0, 0, 0]
        #         n, m, r, d = node = cache.setdefault(parent, [0, 0, 0, 0])
        #         node[:] = [n + (idx < 0), max(m, mtime), r + rsize, d + dsize]
        # return cache
        def dfs(root: dict, base: str, cache: dict) -> tuple[dict, int, int, int]:
            nfile = mtime = rsize = dsize = 0
            for part, node in root.items():
                path = base + ('/' if base else '') + part
                if isinstance(node, dict):
                    m, r, d = dfs(node, path, cache)[1:]
                else:
                    m, r, d = node[1:]
                    nfile += 1
                mtime, rsize, dsize = max(mtime, m), rsize + r, dsize + d
            if base:
                cache[base] = [nfile, mtime, rsize, dsize]
            return cache, mtime, rsize, dsize
        return dict(sorted(dfs(self.tree, '', {})[0].items()))

    @classmethod
    def load(cls, path: Path, view: bool = False) -> typing.Self:
        obj = super().load(path)
        if view and (pimg := path.with_suffix('.jpg')).is_file():
            obj.view = Image.open(pimg).copy()
        if obj.fcnt and not obj.sraw and isinstance(next(iter(obj))[1][0], str):
            sraw = 0
            for _, node in obj:
                sraw += node[1]
                node[:] = [
                    int(typing.cast(str, node[0]).split('.')[0], 16),
                    int(node[2] * 1e6), node[1], 0
                ]
            obj.sraw = sraw                             # IOMixin.__setattr__ is slow
        return obj

    def dump(self, path: Path) -> Path:
        self.view and self.view.save(path.with_suffix('.jpg'))
        return super().dump(path)


class SnapEngine:
    '''Engine to create, restore, export, delete and summary snapshots'''
    @classmethod
    def create(
        cls, cfg: SnapConfig, type: str | SnapRecord.Type = 'manual', pid: int | None = None,
        log: typing.Callable[[str, float], None] | None = None
    ) -> Path:
        '''
        Create a snapshot

        Args:
            cfg (SnapConfig): provide sdir, bdir, comp, bcnt
            type (str | SnapRecord.Type, optional): 'watch', 'sched', 'hotkey' or default 'manual'
            pid (int, optional): capture screenshot for specified process id
            log (Callable[[str, float], None], optional): callback to log progress

        Returns:
            Path: record path to the created snapshot
        '''
        try:
            if (view := capture(pid) if pid and pid > 1 else None) and log:
                log(f'Captured {view.size} for {pid}', 0)
        except Exception:
            view = None
        snap = SnapRecord(SnapRecord.Type(type), cfg.sdir, cfg.bdir / 'blob', view=view)
        hdir = str(snap.hdir.mkdirp()) + '/'
        files: dict[Path, tuple[int, int, int, int]] = {}   # hval, mtime, rsize, dsize
        hists: dict[str, tuple[Path, int, int, int]] = {    # blob, mtime, rsize, dsize
            k: v for s in cls.summary(cfg.bdir, check=True)[::-1]
            for k, v in s.flat.items() if s.sdir == snap.sdir
        }
        log and log(f'Found {len(hists)} blob files', 0)

        def worker(src: Path, st: os.stat_result) -> Path:
            rpath, mtime, rsize = src.relative_to(snap.sdir), st.st_mtime_ns // 1000, st.st_size
            if (hist := hists.get(str(rpath))) is not None:
                dst, *stat, dsize = hist
            else:
                dst, stat, dsize = Path(), [0, 0], 0
            if stat == [mtime, rsize] and (not rsize or dsize):
                pass
            elif rsize < 4096 or not cfg.comp:  # small files or no compression
                with open(src, 'rb') as f:
                    hobj = hashlib.file_digest(f, hashlib.md5)
                    dst = Path(hdir + hobj.hexdigest()[:16])
                with suppress(OSError):
                    shutil.copy2(src, dst)
                dsize = rsize
            elif rsize < BUFSIZE:               # medium files: load into memory
                with open(src, 'rb') as f:
                    raw = f.read()
                rst = zstd.compress(raw)
                if (dsize := min(len(rst), rsize)) < rsize:
                    dst = Path(hdir + hashlib.md5(raw).hexdigest()[:16] + '.zstd')
                    with suppress(OSError), open(dst, 'wb') as f:
                        f.write(rst)
                        shutil.copystat(src, dst)
                else:                           # zstd compression is not effective
                    dst = Path(hdir + hashlib.md5(raw).hexdigest()[:16])
                    with suppress(OSError):
                        shutil.copy2(src, dst)
            else:                               # large files: chunk by chunk
                tmp = tempfile.NamedTemporaryFile(delete=False, dir=snap.hdir).name
                hobj = hashlib.md5()
                with open(src, 'rb') as fin, zstd.open(tmp, 'wb') as fout:
                    while buf := fin.read(BUFSIZE):
                        hobj.update(buf)
                        fout.write(buf)
                if (dsize := min(os.path.getsize(tmp), rsize)) < rsize:
                    dst = Path(hdir + hobj.hexdigest()[:16] + '.zstd')
                    with suppress(OSError):
                        shutil.move(tmp, dst)
                        shutil.copystat(src, dst)
                else:                           # zstd compression is not effective
                    dst = Path(hdir + hobj.hexdigest()[:16])
                    with suppress(OSError):
                        os.unlink(tmp)
                        shutil.copy2(src, dst)
            files[rpath] = (int(dst.stem, 16), mtime, rsize, dsize)
            return rpath

        paths = list(walk_filter(cfg.sdir, cfg.incs, cfg.excs, stat=True))
        snap.fcnt, size, sraw = len(paths), 0, 0
        with poolmap(snap.fcnt) as pmap:
            for i, rpath in enumerate(pmap(worker, *zip(*paths, strict=True)), 1):
                log and log(str(rpath), i / snap.fcnt)
        for rpath in sorted(files):
            node, parts = snap.tree, rpath.parts or ['.']
            for part in parts[:-1]:
                node = node.setdefault(part, {})
            node[parts[-1]] = files[rpath]
            size += files[rpath][-1]
            sraw += files[rpath][-2]
        snap.size, snap.sraw = size, sraw
        path = snap.dump(cfg.bdir / strftime(snap.time, '%Y%m%d-%H%M%S-%f.zstd'))
        for s in cls.summary(cfg.bdir)[cfg.bcnt:]:
            cls.delete(s.path)
        return path

    @classmethod
    def restore(
        cls, record: Path, member: tuple[str, ...] | None = None, sdir: Path | None = None,
        sync: bool = False, log: typing.Callable[[str, float], None] | None = None
    ) -> Path:
        '''
        Restore a snapshot to specified directory

        Args:
            record (Path): SnapRecord path
            member (tuple[str, ...], optional): filter files by relative paths
            sdir (Path, optional): source directory (default: sdir of record)
            sync (bool, optional): keep sdir layout exactly same as record (default: False)
            log (Callable[[str, float], None], optional): callback to log progress

        Returns:
            Path: record path
        '''
        snap = SnapRecord.load(record)
        sdir = sdir or snap.sdir
        srcs: list[Path] = []
        dsts: dict[Path, str] = {}
        dels: dict[Path, str] = {}
        for rel in snap.flat:
            if member and not rel.startswith(member):
                continue
            srcs.append(snap.flat[rel][0])
            dsts[sdir / rel] = rel
        log and log(f'Found {len(dsts)} files to restore', 0)
        for path in walk_filter(sdir) if sync else []:
            rel = str(path.relative_to(sdir))
            if (not member or rel.startswith(member)) and rel not in snap.flat:
                dels[path] = rel
        sync and log and log(f'Found {len(dels)} file to delete', 0)
        for rel in snap.dirs:
            if not member or rel.startswith(member):
                (sdir / rel).mkdirp()
        total = len(dsts) + len(dels)
        with poolmap(total) as pmap:
            def worker(src: Path, dst: Path) -> Path:
                with suppress(OSError):
                    if src.suffix == '.zstd':
                        with zstd.open(src, 'rb') as fin, open(dst, 'wb') as fout:
                            shutil.copyfileobj(fin, fout)
                        shutil.copystat(src, dst)
                    else:
                        shutil.copy2(src, dst)
                return dst
            for i, path in enumerate(pmap(worker, srcs, dsts), 1):
                log and log(dsts[path], i / total)
            for i, path in enumerate(pmap(lambda x: x.unlink() or x, dels), len(dsts) + 1):
                log and log(dels[path], i / total)
        return record

    @classmethod
    def export(
        cls, record: Path, output: Path, view: bool = True,
        log: typing.Callable[[str, float], None] | None = None
    ) -> Path:
        '''
        Export a snapshot to an zip file

        Args:
            record (Path): SnapRecord path
            output (Path): path to zipfile or directory
            view (bool, optional): integrate screenshot jpg in zip file (default: True)
            log (Callable[[str, float], None], optional): callback to log progress

        Returns:
            Path: absolute path to the exported zip file
        '''
        snap = SnapRecord.load(record)
        if not output.name:
            output /= record.stem
        output = output.with_suffix('.zip').touchp()
        with poolmap(snap.fcnt) as pmap, PZipFile(output, 'w', zipfile.ZIP_DEFLATED) as zf:
            def worker(rel: str) -> str:
                path = snap.flat[rel][0]
                zinfo = zipfile.ZipInfo.from_file(path, rel)
                zinfo.compress_type = zf.compression
                if hasattr(zinfo, '_compresslevel'):
                    setattr(zinfo, '_compresslevel', zf.compresslevel)
                with (zstd.open if path.suffix == '.zstd' else open)(path, 'rb') as fin:
                    zf.writefile(zinfo, typing.cast(typing.BinaryIO, fin))
                return rel
            for i, rel in enumerate(pmap(worker, snap.flat), 1):
                log and log(rel, i / snap.fcnt)
            if view and (path := record.with_suffix('.jpg')).is_file():
                zf.write(path, path.name)
        return output

    @classmethod
    def delete(cls, record: Path, log: typing.Callable[[str, float], None] | None = None) -> Path:
        '''
        Delete a snapshot and cleanup unused files

        Args:
            record (Path): SnapRecord path
            log (Callable[[str, float], None], optional): callback to log progress

        Returns:
            Path: record path
        '''
        hdir = SnapRecord.load(record).hdir
        snaps = cls.summary(record.parent)
        if hdir.parent != record.parent:
            snaps += cls.summary(hdir.parent)
        log and log(f'Found {len(snaps)} snapshots', 0)
        used = {node[0] for snap in snaps if snap.path != record for _, node in snap}
        dels: dict[str, str] = {}
        with suppress(OSError), os.scandir(hdir) as it:
            for e in it:
                with suppress(ValueError):
                    if not e.is_file() or int(e.name.split('.')[0], 16) in used:
                        continue
                dels[e.path] = e.name
        total = len(dels)
        log and log(f'Found {total} blob files to delete', 0)
        with poolmap(total) as pmap:
            for i, path in enumerate(pmap(lambda x: os.unlink(x) or x, dels), 1):
                log and log(dels[path], i / total)
        record.with_suffix('.jpg').unlink(missing_ok=True)
        record.unlink()
        return record

    @classmethod
    def summary(
        cls, bdir: Path, first: str = '', check: bool = False, view: bool = False
    ) -> list[SnapRecord]:
        '''
        List all snapshots with newest first

        Args:
            bdir (Path): SnapConfig.backup_directory
            first (str, optional): only report the first one sorted by 'mtime', 'size' or 'name'
            check (bool, optional): validate blob files (default: False)
            view (bool, optional): include view information (default: False)

        Returns:
            list[SnapRecord]
        '''
        if not bdir.is_dir():
            return []
        if not hasattr(cls, '_cache'):
            cls._cache = {}
        paths: dict[Path, tuple[float, int, str]] = {}
        with suppress(OSError), os.scandir(bdir) as it:
            for e in it:
                if e.is_file() and e.name.endswith(('.json', '.zstd')):
                    paths[Path(e.path)] = (e.stat().st_mtime, e.stat().st_size, e.name)
        cache = cls._cache.setdefault((str(bdir), bool(view), bool(check), str(first)), {'hash': 0})
        oldval, cache['hash'] = cache['hash'], hash(f'{bdir.stat().st_mtime_ns}{paths.values()}')
        if oldval == cache['hash']:
            return cache['data']
        if first:
            col = {'mtime': 0, 'size': 1, 'name': 2}.get(first, 0)
            paths = dict(sorted(paths.items(), key=lambda x: x[1][col], reverse=True))
        snaps: list[SnapRecord] = []
        for path in paths:
            if first and snaps:
                break
            try:
                snaps.append(snap := SnapRecord.load(path, view))
                assert check
            except Exception:
                continue
            stats = cls._cache.setdefault(snap.hdir, {'time': 0, 'data': {}})
            oldval, stats['time'] = stats['time'], snap.hdir.stat().st_mtime_ns
            if oldval != stats['time']:                             # update stat cache
                stats['data'].clear()
                with suppress(OSError), os.scandir(snap.hdir) as it:
                    stats['data'] = {e.name: e.stat().st_size for e in it}
            hdir = str(snap.hdir) + '/'
            for rel, node in snap:
                if (hstr := f'{node[0]:016x}') in stats['data']:
                    node[3] = stats['data'][hstr]
                    continue
                if (comp := hstr + '.zstd') in stats['data']:
                    node[3] = stats['data'][comp]
                    continue
                for prev in snaps[-2::-1]:
                    with suppress(KeyError):
                        hval, *_, dsize = prev[rel]
                        if hval == node[0]:
                            break
                else:
                    try:
                        dsize = os.stat(hdir + hstr).st_size
                    except OSError:
                        try:
                            dsize = os.stat(hdir + comp).st_size
                        except OSError:
                            dsize = 0
                if not dsize or (node[3] and node[3] != dsize):     # blob file miss
                    node[3] = 0
                else:                                               # blob file hit
                    node[3] = dsize
        cache['data'] = sorted(snaps, key=lambda x: x.time, reverse=True)
        return cache['data']


class SnapRouter(http.server.BaseHTTPRequestHandler):
    '''Simple router to register callback functions and handle http requests'''
    route: dict[str, dict[str, typing.Any]] = {}

    @staticmethod
    def getname(obj: typing.Any) -> str: return getattr(obj, '__name__', str(obj))

    @classmethod
    def from_port(
        cls, port: int, host: str = 'localhost'
    ) -> tuple[threading.Thread, http.server.ThreadingHTTPServer]:
        srv = http.server.ThreadingHTTPServer((host, port), cls)
        return threading.Thread(target=srv.serve_forever, name='httpd', daemon=True), srv

    @classmethod
    def register(cls, func: typing.Callable[..., typing.Any], path: str = '') -> None:
        sig = inspect.signature(func)
        cls.route[path or cls.getname(func)] = {'func': func, 'meta': {
            'desc': inspect.getdoc(func) or '',
            'params': {
                n: {
                    'type': cls.getname(p.annotation),
                    'default': None if p.default is p.empty else p.default,
                    'required': p.default is p.empty,
                }
                for n, p in sig.parameters.items()
                if n != 'self' and p.kind not in [p.VAR_POSITIONAL, p.VAR_KEYWORD]
            },
            'return': cls.getname(sig.return_annotation)
        }}

    def send_json(self, data: dict, code: int = 200) -> None:
        self.send_response(code)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data, default=str).encode())

    def do_GET(self) -> None:
        '''
        Simple HTTP Server to handle JSON requests and response in JSON

        +--------+-------+--------------------------------------+
        | Method | Path  | Description                          |
        +--------+-------+--------------------------------------+
        | GET    | /     | return this help message             |
        | GET    | /apis | list all available functions         |
        | POST   | /apis | call functions with given parameters |
        +--------+-------+--------------------------------------+

        Examples:

        ```bash
        curl -X GET http://localhost:<PORT>/apis

        curl -X POST http://localhost:<PORT>/apis \\
             -H 'Content-Type: application/json' \\
             -d '{"summary": {"first": "size"}}'
        ```

        ```python
        import requests
        URL = 'http://localhost:<PORT>/apis'
        apis = requests.get(URL).json()

        create_then_summary = {'create': None, 'summary': {'first': 'mtime'}}
        print(requests.post(URL, json=create_then_summary).json())
        ```

        ```javascript
        fetch('http://localhost:<PORT>/apis', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({delete: {record: 'C:/backups/111.json'}, summary: null}),
        }).then(res => res.json()).then(console.log);
        ```

        On success:
        ```json
        {"create": "...", "summary": [...], "delete": "...", ...}
        ```

        On error:
        ```json
        {"error": "Invalid request: ..."}
        ```
        '''
        if self.path == '/apis':
            self.send_json({key: val['meta'] for key, val in self.route.items()})
        else:
            self.send_response(200)
            self.send_header('Content-Type', 'text/plain')
            self.end_headers()
            self.wfile.write((inspect.getdoc(self.do_GET) or '').encode())

    def do_POST(self) -> None:
        try:
            assert self.path == '/apis', f'unknown path {self.path}'
            content_length = int(self.headers['Content-Length'])
            data = json.loads(self.rfile.read(content_length).decode())
            rst = {}
            for name, param in data.items():
                assert name in self.route, f'unknown callback {name}'
                assert isinstance(param, (dict, type(None))), f'unknown parameter {param}'
                rst[name] = self.route[name]['func'](**(param or {}))
            self.send_json(rst)
        except json.JSONDecodeError:
            self.send_json({'error': 'Invalid JSON'}, 400)
        except AssertionError as e:
            self.send_json({'error': f'Invalid request: {e}'}, 400)
        except Exception as e:
            self.send_json({'error': f'Request failed: {e}'}, 500)


class SnapBroker:
    '''Manage config, engine, router and services (watchdog, scheduler etc.)'''
    @dataclasses.dataclass
    class _Service:
        data: typing.Any = None
        task: threading.Thread | None = None
        stop: threading.Event = dataclasses.field(default_factory=threading.Event)
        step: threading.Event = dataclasses.field(default_factory=threading.Event)

    def __init__(self, cfg: str | Path | None = None, srv: bool = True, verbose: int = 0) -> None:
        self._start: int | bool = 0
        self._nosrv = not srv
        self._level = int(verbose or 0)
        self._mutex = threading.Condition()
        self._watch = watchdog.observers.Observer()
        self._snaps = self._Service({})
        self._sched = self._Service()
        self._psync = self._Service()
        self._httpd = self._Service()
        self.engine = SnapEngine()
        self.config = SnapConfig()
        self.update(self.config.asdict() if cfg is None else cfg)
        for attr, func in inspect.getmembers(self.__class__, callable):
            if not attr.startswith(('_', 'on_')):
                SnapRouter.register(func)

    __getitem__ = __getattr__ = lambda self, key: getattr(self.config, key)

    def __setitem__(self, key: str, val: typing.Any) -> None:
        if key in self.config.__aliases__:
            key = self.config.__aliases__[key]
        if not hasattr(self.config, key):
            return
        if hasattr(self, f'_set_{key}'):
            getattr(self, f'_set_{key}')(val)
        else:
            setattr(self.config, key, val)

    def __setattr__(self, key: str, val: typing.Any) -> None:
        if 'config' in self.__dict__ and (
            key in self.config.__aliases__
            or hasattr(self.config, key)
        ):
            logger.error(f'setattr {key} will not affect config. use setitem instead')
        else:
            super().__setattr__(key, val)

    @contextmanager
    def _inject(self, k: dict) -> typing.Generator[dict, None, None]:
        newline = False
        if self._level > 1:
            k.setdefault('log', lambda p, c: logger.debug(f'{c:7.2%} {p}'))
        elif self._level and sys.stdout.isatty():
            def cprint(path: Path, pcent: float) -> None:
                nonlocal newline
                newline = True
                print(f'\r\033[K{pcent:7.2%} {path}', end='', flush=True)
            k.setdefault('log', cprint)
        try:
            yield k
            if self.config.succ and not self._nosrv:
                play_sound(self.config.succ)
        except Exception:
            if self.config.fail and not self._nosrv:
                play_sound(self.config.fail)
            raise
        finally:
            if newline:
                print()

    @property
    def srvs(self) -> dict:
        '''State of background services'''
        return {
            'watch': self._watch.is_alive(),
            'sched': self._sched.task is not None and self._sched.task.is_alive(),
            'httpd': self._httpd.task is not None and self._httpd.task.is_alive(),
            'psync': self._psync.task is not None and self._psync.task.is_alive(),
            'hotkey': any(set(getattr(keyboard, '_hotkey', {})) & {
                self.config.knew, self.config.ktog, self.config.kdel
            }),
        }

    def preset(self, path: Path, name: str = '') -> dict:
        '''
        Parse presets from EZ Auto Backup format files (e.g. EZAB/GAMELIST.ERAB)

        Args:
            path (Path): path to presets file
            name (str, optional): preset name to use

        Returns:
            dict: parsed presets

        Examples:
            >>> broker = SnapBroker()
            >>> broker.preset('D:/EZAB/GAMELIST.ERAB')['games']
            {                                       # example
                <Game name>: [                      # 'Project Zomboid'
                    <Save file basename>,           # 'Map'
                    <Save file extension>,          # '.bin'
                    <Game process>,                 # 'ProjectZomboid64.exe'
                    <Save file path>,               # '<UserName>\\Zomboid'
                    <Saves in separate folder>,     # 1
                    <Delete before restore>,        # 0
                    <Only backup single file>,      # 1: Map*.bin, 0: Map.bin
                ],
                ...
            }
            >>> broker.preset('D:/EZAB/GAMELIST.ERAB', name='Project Zomboid')['result']
            Using sdir=~/Zomboid and proc=ProjectZomboid64.exe
        '''
        data = {'games': {}, 'extra': {}, 'result': ''}
        info = configparser.ConfigParser(default_section='Info')
        with suppress(OSError), open(abspath(path), encoding='utf-8') as f:
            for row in csv.reader(f, delimiter='#'):
                if not row:
                    continue
                if row[0] == 'END':
                    break
                data['games'][row[0]] = row[1:]
            info.read_string(f.read())
        for sname, section in info.items():
            data['extra'].setdefault(sname.lower(), {}).update(section.items())
        if name not in data['games']:
            data['result'] = f'{name} not found'
        else:
            sdir = abspath(re.sub(r'<(\w+)>', lambda m: {
                'id': '*',
                'steam': where('Valve\\Steam', 'InstallPath', '~/.steam'),
                'ubisoft': where('Ubisoft\\Launcher', 'InstallDir', '~/.ubisoft'),
                'appdata': '~/AppData',
                'username': '~',
                'documents': '~/Documents',
                'mydocuments': '~/Documents',
            }.get(m.group(1).lower(), ''), data['games'][name][3]))
            for i, part in enumerate(sdir.parts):
                if not set(part).intersection({'*', '?', '[', ']'}):
                    continue
                base, pattern = Path(*sdir.parts[:i]), os.sep.join(sdir.parts[i:])
                with suppress(Exception):
                    if pattern:
                        self.config.sdir = next(base.glob(pattern))
                    elif base.is_dir():
                        self.config.sdir = base
                    self.config.proc = data['games'][name][2]
                break
            data['result'] = f'Using sdir={self.config.sdir} and proc={self.config.proc}'
        return data

    def update(self, cfg: dict | str | Path | None = None) -> dict[str, typing.Any]:
        '''
        Update configuration from file or string

        Args:
            cfg (dict | str | Path, optional): config data or config file or JSON string

        Notes:
            If cfg is an absolute path, replace current config with the one from file.
            If str, make sure it exists. If pathlib.Path, this function ensure file exists.

        Returns:
            dict: current configuration

        Examples:
            >>> broker = SnapBroker()
            >>> broker.config.path                                  # config in memory
            ''
            >>> broker.update(None)                                 # get current config
            {'http_server_port': 9999, 'backup_max_count': 20, ...}
            >>> broker.update({'port': 0, 'bcnt': 0})               # support aliases
            {'http_server_port': 0, 'backup_max_count': 0, ...}
            >>> broker.update('{"http_server_port": 8888}')         # from JSON string
            {'http_server_port': 8888, 'backup_max_count': 10, ...}
            >>> broker.update('/absolute/path/to/config.json')      # from file
            {'http_server_port': 9999, 'backup_max_count': 10, ...}
            >>> broker.config.path                                  # path changed
            Path('/absolute/path/to/config.json')
        '''
        target = self.config
        data = cfg if isinstance(cfg, dict) else {}
        if isinstance(cfg, str):
            if '{' in cfg or ':' in cfg:
                data = json_repair.loads(cfg) if json_repair else json.loads(cfg)
                if not isinstance(data, dict):
                    data = {}
            elif (path := abspath(cfg)).is_file():
                target = SnapConfig.load(path)
                data = target.asdict()
        elif isinstance(cfg, pathlib.Path):
            if not cfg.is_file():
                SnapConfig().dump(cfg)
            target = SnapConfig.load(cfg)
            data = target.asdict()
        with self._mutex:
            if target.path != self.config.path:
                self.start = 0
                self._snaps.data.clear()
                self.config.path.name and self.config.dump(self.config.path)
                self.config.path = target.path
            for key, val in data.items():
                self[key] = val
        return self.config.asdict()

    def create(self, type: str | SnapRecord.Type = 'manual', **k) -> Path:
        '''
        Create a new snapshot with current SnapConfig

        Args:
            type (str | SnapRecord.Type, optional): 'watch', 'sched', 'hotkey' or default 'manual'

        Returns:
            Path: record path to the created snapshot
        '''
        with self._mutex, self._inject(k):
            self._mutex.notify_all()
            k.setdefault('pid', self.start)
            return self.engine.create(self.config, str(type), **k)

    def restore(self, record: Path, *member: str, **k) -> Path:
        '''
        Restore a snapshot from backup directory

        Args:
            record (Path): record path
            member (tuple[str, ...], optional): filter files by relative paths

        Returns:
            Path: record path

        Examples:
            >>> broker = SnapBroker()
            >>> record = random.choice(broker.summary())
            >>> broker.restore(record.path)
            Path('/absolute/path/to/<record.path>')
        '''
        with self._mutex, self._inject(k):
            self._mutex.notify_all()
            k.setdefault('sync', True)
            old = (self.config.watch, self.config.sched)
            self.config.watch = self.config.sched = False
            rst = self.engine.restore(abspath(record), tuple(map(str, member)), **k)
            self.config.watch, self.config.sched = old
        return rst

    def export(self, record: Path, output: Path, **k) -> Path:
        '''
        Export current configuration to file or string

        Args:
            record (Path): record path
            output (Path): output path

        Returns:
            Path: absolute path to the exported zip file

        Examples:
            >>> broker = SnapBroker()
            >>> record = random.choice(broker.summary())
            >>> broker.export(record.path, '~/save')
            Path('C:/Users/<username>/save.zip')
            >>> broker.export(record.path, 'D:/')
            Path('D:/<record>.zip')
            >>> broker.export(record.path, 'D:/test.rar')
            Path('D:/test.zip')
        '''
        with self._mutex, self._inject(k):
            self._mutex.notify_all()
            return self.engine.export(abspath(record), abspath(output), **k)

    def delete(self, record: Path, **k) -> Path:
        '''
        Delete a snapshot with current SnapConfig

        Args:
            record (Path): record path

        Returns:
            Path: record path

        Examples:
            >>> broker = SnapBroker()
            >>> broker.delete(random.choice(broker.summary()).path)
        '''
        with self._mutex, self._inject(k):
            self._mutex.notify_all()
            return self.engine.delete(abspath(record), **k)

    def delete_latest(self, **k) -> Path | None:
        '''Delete the latest snapshot in backup directory'''
        for snap in self.summary()[:1]:
            return self.delete(snap.path, **k)

    def delete_oldest(self, **k) -> Path | None:
        '''Delete the oldest snapshot in backup directory'''
        for snap in self.summary()[-1:]:
            return self.delete(snap.path, **k)

    def delete_all(self, **k) -> list[Path]:
        '''Delete all snapshots in backup directory'''
        return [self.delete(snap.path, **k) for snap in self.summary()]

    def summary(self, **k) -> list[SnapRecord]:
        '''
        Get summary of all snapshots with current SnapConfig

        Returns:
            list[SnapRecord]

        Examples:
            >>> broker = SnapBroker()
            >>> broker.summary()
            [SnapRecord(type=xxx, sdir=xxx, hdir=xxx, ...), ...]
            >>> broker.summary()[0].flat
            {<relpath>: [<fullpath>, <mtime>, <rsize>, <dsize>], ...}
        '''
        with self._mutex:
            return self.engine.summary(self.config.bdir, **k)

    def toggle_mode(self, sync: bool = False, start: int | bool | None = None) -> int | bool:
        '''
        Switch between tri-state: manual start | manual stop | auto sync

        Args:
            sync (bool, optional): switch to sync mode (default: False)
            start (int | bool | None, optional): start/stop the service (default: None)

        Returns:
            int | bool: current mode, int for sync, bool for manual

        Examples:
            >>> broker = SnapBroker()
            >>> proc = subprocess.Popen(broker.syncwith_process)
            >>> broker.start
            <proc.pid>                          # sync mode (process running)
            >>> proc.terminate()
            >>> broker.start
            0                                   # sync mode (process not running)
            >>> broker.toggle_mode()
            False                               # turn to manual mode (not started)
            >>> broker.toggle_mode()
            True                                # toggle manual mode (started)
            >>> broker.toggle_mode(sync=True)
            0                                   # turn to sync mode (not started)
        '''
        with self._mutex:
            if sync:
                self.start = pidof(self.config.proc)    # sync with process
            elif isinstance(start, (int, bool)):
                self.start = start
            elif isinstance(self.start, bool):
                self.start = not self.start             # start / stop
            elif self.start or self.config.proc:
                self.start = bool(self.start)           # manual mode
            else:
                self.start = True                       # 0 => False => True
        return self.start

    def _set_start(self, new: bool | int) -> None:
        old, self._start = self.start, new
        if not old and new and self.config.sched:
            self._sched.step.set()

    start = property(lambda s: s._start, _set_start)
    snaps = property(lambda s: s._snaps.data)

    def on_snaps(self, callback: typing.Callable[[], None] | bool, intv: int = 5) -> None:
        '''SnapBroker.summary() is slow for UI so run it in a thread and cache the result'''
        if callback is True:
            return self._snaps.step.set()
        self._snaps.stop.set()
        self._snaps.step.set()
        if not callable(callback):
            return self._snaps.task.join() if self._snaps.task else None
        self._snaps.stop.clear()

        def loop() -> None:
            while not self._snaps.stop.is_set():
                last = self._snaps.data
                self._snaps.data = {str(x.path): x for x in self.summary(view=True)}
                if list(last) != list(self.snaps):
                    callback()
                self._snaps.step.wait(intv)
                self._snaps.step.clear()
        self._snaps.task = threading.Thread(target=loop, name='summary', daemon=True)
        self._snaps.task.start()

    def _set_watchdog_enabled(self, v: bool) -> None:
        self.config.watch = v
        self._watch.unschedule_all()
        if not self.config.watch or self._nosrv:
            return

        class NestHandler(watchdog.events.FileSystemEventHandler):
            def on_modified(s, event: watchdog.events.FileSystemEvent) -> None:
                if event.is_directory or not self.start:
                    return
                if isinstance(event.src_path, bytes):
                    event.src_path = event.src_path.decode('utf-8')
                logger.debug(f'Modified {Path(event.src_path)}')
                if hasattr(s, 'debounce'):
                    s.debounce.cancel()
                s.debounce = threading.Timer(
                    self.config.wintv, self.create, (SnapRecord.Type.WATCH,)
                )
                s.debounce.start()
        self._watch.schedule(NestHandler(), self.config.sdir, recursive=True)
        if not self._watch.is_alive():
            self._watch.name = 'observer'
            self._watch.start()

    def _set_schedule_enabled(self, v: bool) -> None:
        self.config.sched = v
        self._sched.stop.set()
        self._sched.step.set()
        if not self.config.sched or self._nosrv:
            return self._sched.task.join() if self._sched.task else None
        self._sched.stop.clear()

        def loop() -> None:
            while not self._sched.stop.is_set():
                intv, tout = self.config.sintv, not self._sched.step.wait(self.config.sintv)
                if (tout or intv != self.config.sintv) and self.start:
                    self.create(SnapRecord.Type.SCHED)
                self._sched.step.clear()
        self._sched.task = threading.Thread(target=loop, name='scheduler', daemon=True)
        self._sched.task.start()

    def _set_schedule_seconds(self, v: int) -> None:
        self.config.sintv = v
        self._sched.step.set()

    def _set_http_server_port(self, v: int) -> None:
        self.config.port = v
        alive = self._httpd.task is not None and self._httpd.task.is_alive()
        if alive and self._httpd.data.server_port != self.config.port:
            self._httpd.data.shutdown()
            self._httpd.data.server_close()
            self._httpd.task.join(1)
        if self.config.port and not alive and not self._nosrv:
            self._httpd.task, self._httpd.data = SnapRouter.from_port(self.config.port)
            self._httpd.task.start()

    def _set_syncwith_process(self, v: str) -> None:
        self.config.proc = (v or '').lower().replace('.exe', '')
        if not self.config.proc or self._nosrv:
            self._psync.stop.set()
            return self._psync.task.join() if self._psync.task else None
        if self._psync.task and self._psync.task.is_alive():
            return
        self._psync.stop.clear()

        def loop(intv: int = 3) -> None:
            while not self._psync.stop.wait(intv):
                if not isinstance(self.start, bool):
                    self.start = pidof(self.config.proc)
        self._psync.task = threading.Thread(target=loop, name='syncwith-process', daemon=True)
        self._psync.task.start()

    def _set_source_directory(self, v: Path) -> None:
        sdir = abspath(v)
        if not sdir.exists():
            raise ValueError('sdir does not exist')
        if self.config.sdir != sdir:
            self.config.sdir = sdir
            self._set_watchdog_enabled(self.config.watch)  # refersh watchdog
        if not self.config.bdir or self.config.bdir.is_relative_to(sdir):
            self._set_backup_directory(sdir.parent / 'snapshots')

    def _set_backup_directory(self, v: Path) -> None:
        bdir = abspath(v)
        if bdir.is_relative_to(self.config.sdir):
            raise ValueError('bdir must be outside of sdir')
        self.config.bdir = bdir

    def _set_preview_filepath(self, v: str) -> None:
        self.config.pimg = v and Path(v) or ''

    @staticmethod
    def _sound_factory(name: str) -> typing.Callable[['SnapBroker', str], None]:
        def wrapper(self, v: str) -> None:
            old, new = getattr(self.config, name), str(v or '')
            if old != new:
                setattr(self.config, name, new)
                new and play_sound(new)
        return wrapper

    @staticmethod
    def _hotkey_factory(name: str, callback: typing.Callable[['SnapBroker'], typing.Any]):
        def wrapper(self, v: str) -> None:
            old, new = getattr(self.config, name), str(v or '')
            with suppress(Exception):
                keyboard.remove_hotkey(old)
            try:
                if new and not self._nosrv:
                    keyboard.add_hotkey(new, lambda: logger.info(f'{name}: {callback(self)}'))
            except Exception as e:
                logger.error(e)
            setattr(self.config, name, new)
        return wrapper

    _set_sound_of_success = _sound_factory('succ')
    _set_sound_of_failure = _sound_factory('fail')
    _set_hotkey_of_create = _hotkey_factory('knew', lambda s: s.create(SnapRecord.Type.HOTKEY))
    _set_hotkey_of_toggle = _hotkey_factory('ktog', lambda s: s.toggle_mode(start=not s.start))
    _set_hotkey_of_delete = _hotkey_factory('kdel', lambda s: s.delete_latest())

    def on_hotkey(
        self, name: typing.Literal['knew', 'ktog', 'kdel'],
        tout: int = 5, log: typing.Callable[[str], None] | None = None
    ) -> str:
        '''
        Listen for keyboard events and record a hotkey

        Args:
            name (str): must be 'knew', 'ktog' or 'kdel'
            tout (int): seconds to wait for key press
            log (Callable[str, None], optional): callback to log key bindings

        Returns:
            str: new hotkey

        Notes:
            1. All keys will be captured and suppressed during recording
            2. Press `esc` to cancel recording and return previous value
            3. If no keys pressed until timeout then return '' (cleared)
        '''
        old, self[name] = self[name], ''                    # disable current hotkey
        buf, que = {}, queue.Queue()
        stop = keyboard.hook(que.put, suppress=True)        # start record
        try:
            while True:
                evt = que.get(timeout=tout)
                assert 'esc' not in evt.name
                buf[evt.name] = evt.event_type == 'up'
                if not buf[evt.name]:                       # key pressed
                    log and log('+'.join(buf))
                elif not all(buf.values()):                 # not released
                    continue
                elif all(map(keyboard.is_modifier, buf)):   # no valid key
                    log and log('+'.join(buf) + '+?')
                else:                                       # all released
                    self[name] = '+'.join(buf)
                    break
        except (AssertionError, KeyboardInterrupt):         # cancel record
            self[name] = old
        except queue.Empty:                                 # timeout
            pass
        finally:
            stop()
        return self[name]


class UIMixin:
    langs = {
        'en': {
            'en': 'English', 'lang': 'Language', 'ready': 'Ready', 'error': 'Error',
            'sdir': 'Source', 'bdir': 'Backup', 'select': 'Select', 'browse': 'Open',
            'cancel': 'Cancel', 'drive': 'Drive', 'path': 'Paths', 'opts': 'Options',
            'watch': 'Watchdog', 'wintv': 'Debounce (s)', 'port': 'HTTP Server Port',
            'sched': 'Schedule', 'sintv': 'Interval (s)', 'bcnt': 'Max Backup Count',
            'knew': 'Create', 'ktog': 'Start / Stop', 'kdel': 'Delete Latest',
            'succ': 'Notify success', 'fail': 'Notify failure', 'proc': 'Game Process',
            'pimg': 'Thumbnail', 'manual': 'Manual', 'hotkey': 'Hotkey',
            'snaps': 'Snapshots', 'type': 'Type', 'start': 'Start', 'stop': 'Stop',
            'files': 'Files', 'size': 'File Size', 'mtime': 'Last Modified',
            'create': 'Create', 'restore': 'Restore', 'export': 'Export', 'delete': 'Delete',
            'rename': 'Rename', 'on': 'On', 'off': 'Off', 'yes': 'Yes', 'no': 'No',
            'show': 'Show GUI', 'refresh': 'Refresh', 'tray': 'System Tray', 'exit': 'Exit',
        },
        'zh': {
            'zh': '中文', 'lang': '语言', 'ready': '就绪', 'error': '错误',
            'sdir': '存档目录', 'bdir': '备份目录', 'select': '选择', 'browse': '打开',
            'cancel': '取消', 'drive': '磁盘', 'path': '路径', 'opts': '配置',
            'watch': '监控备份', 'wintv': '防抖 (秒)', 'port': 'HTTP 端口',
            'sched': '定时备份', 'sintv': '间隔 (秒)', 'bcnt': '最多备份数',
            'knew': '新建备份', 'ktog': '启停任务', 'kdel': '删除最新',
            'succ': '成功提示', 'fail': '失败提示', 'proc': '跟随进程',
            'pimg': '缩略图', 'manual': '手动', 'hotkey': '快捷键',
            'snaps': '个备份', 'type': '类型', 'start': '开始', 'stop': '停止',
            'files': '个文件', 'size': '文件大小', 'mtime': '修改时间',
            'create': '新建', 'restore': '恢复', 'export': '导出', 'delete': '删除',
            'rename': '重命名', 'on': '已启用', 'off': '已关闭', 'yes': '是', 'no': '否',
            'show': '显示页面', 'refresh': '刷新', 'tray': '系统托盘', 'exit': '退出',
        }
    }

    @dataclasses.dataclass
    class _Preview:
        size: tuple[int, int] = (0, 0)
        path: Path | None = None
        image: Image.Image | None = None
        sized: RichPixels | ImageTk.PhotoImage | None = None

        def load(self, e: Image.Image | Path | bool) -> bool:
            '''Return True if image loaded for preview, else False'''
            if isinstance(e, Image.Image):                          # show screenshot
                if hasattr(e, 'filename'):
                    return self.load(abspath(e.filename))
                if self.image != e:
                    self.path, self.size, self.image = None, (0, 0), e
            elif isinstance(e, Path):                               # show thumbnail
                if self.path == e:
                    return True
                with suppress(OSError):
                    if e.suffix == '.zstd':
                        with zstd.open(e, 'rb') as f:
                            self.image = Image.open(typing.cast(typing.IO, f)).copy()
                    else:
                        self.image = Image.open(e).copy()
                    self.path, self.size = e, (0, 0)
            elif not e or not self.image:                           # show nothing
                self.size = (0, 0)
                return False
            return self.image is not None

        def fit(self, W: int, H: int) -> tuple[int, int]:
            '''Return size of the thumbnail to keep ratio for preview'''
            if not self.image:
                return (W, H)
            w, h = self.image.size
            if W > w and H > h:
                return w, h
            scale = min(W / w, H / h)
            return int(w * scale), int(h * scale)

    def __init__(self, brok: SnapBroker | None = None, langdir: Path = BASEDIR, **k) -> None:
        self.brok = brok or SnapBroker(CFGFILE, **k)
        for path in langdir.glob('lang-*.json'):
            if data := load(path):
                self.langs[path.stem[5:]] = data
        self.pctx = self._Preview()

    def __call__(self, k: str) -> str:
        return self.langs[self.brok.lang].get(k, self.langs['en'].get(k, k))


class TUIMixin:
    class AskYesNo(textual.screen.ModalScreen[bool]):
        CSS = '''AskYesNo Static { min-width: 50vw; }'''

        def __init__(self, title: str = '', msg: str = '', subtitle: str = '') -> None:
            self._msg, self._title, self._subtitle = msg, title, subtitle
            super().__init__()

        def compose(self) -> textual.app.ComposeResult:
            app = typing.cast(UIMixin, self.app)
            with textual.containers.Grid(classes='border') as grid:
                grid.border_title = self._title
                grid.border_subtitle = self._subtitle
                yield textual.widgets.Static(self._msg, classes='col2')
                yield textual.widgets.Button(app('yes') + ' (y)', id='y', variant='success')
                yield textual.widgets.Button(app('no') + ' (n)', id='n')

        def on_button_pressed(self, evt: textual.widgets.Button.Pressed) -> None:
            self.dismiss(evt.button.id == 'y')

        def on_key(self, evt: typing.Any) -> None:
            if evt.key.lower() in ['n', 'escape']:
                self.dismiss(False)
            elif evt.key.lower() == 'y':
                self.dismiss(True)

    class AskDirectory(textual.screen.ModalScreen[Path | None]):
        CSS = '''AskDirectory DirectoryTree { height: auto; max-height: 50vh; margin: 1 0; }'''
        base = textual.reactive.reactive(Path())
        path = textual.reactive.reactive(Path())

        class DirOnlyTree(textual.widgets.DirectoryTree):
            def filter_paths(
                self, paths: typing.Iterable[pathlib.Path]
            ) -> typing.Iterable[pathlib.Path]:
                return [p for p in paths if p.is_dir()]

        def __init__(self, path: Path | None = None, base: Path | None = None) -> None:
            super().__init__()
            path = abspath(path or Path(''))
            self.set_reactive(self.__class__.base, abspath(base or path.parent))
            self.set_reactive(self.__class__.path, path.relative_to(self.base))

        @property
        def parts(self) -> str:
            return ''.join(
                f'[@click=screen.rebase("{p}")]{p.name or p.drive}/[/]'
                for p in [self.base, *self.base.parents][::-1]
            )

        def compose(self) -> textual.app.ComposeResult:
            app = typing.cast(UIMixin, self.app)
            with textual.containers.Grid(classes='border') as grid:
                grid.border_title = self.__class__.__name__
                if WINDOWS:
                    drive, drives = self.base.anchor[0], []
                    bitmask = ctypes.windll.kernel32.GetLogicalDrives()
                    for i in range(26):
                        if bitmask & (1 << i):
                            drives.append(chr(i + ord('A')))
                    yield textual.widgets.Label(app('drive') + ':')
                    yield textual.widgets.Select.from_values(drives, value=drive, allow_blank=False)
                with textual.containers.Vertical(classes='col2'):
                    yield textual.widgets.Static(self.parts, id='base')
                    with self.DirOnlyTree(self.base, id='tree') as tree:
                        tree.show_root = False
                    yield textual.widgets.Input(str(self.path), id='path', classes='flat')
                yield textual.widgets.Button(app('select') + ' (y)', id='y', variant='success')
                yield textual.widgets.Button(app('cancel') + ' (n)', id='n')

        def on_directory_tree_directory_selected(self, evt: typing.Any) -> None:
            self.path = evt.path.resolve()

        def on_input_changed(self, evt: textual.widgets.Input.Changed) -> None:
            self.path = abspath(self.base / evt.value)

        def on_select_changed(self, evt: textual.widgets.Select.Changed) -> None:
            if evt.value != self.base.anchor[0]:
                self.path = Path(f'{evt.value}:/')

        def on_button_pressed(self, evt: typing.Any) -> None:
            self.dismiss((self.base / self.path) if evt.button.id == 'y' else None)

        def on_key(self, evt: typing.Any) -> None:
            if evt.key.lower() in ['n', 'escape']:
                self.dismiss(None)
            elif evt.key.lower() == 'y':
                self.dismiss(self.base / self.path)

        def action_rebase(self, base: str | Path) -> None:
            self.base = Path(base)
            self.path = self.base / self.path.name

        def watch_base(self, path: Path) -> None:
            tree = self.query_one('#tree', self.DirOnlyTree)
            if tree.path != self.base:
                tree.path = self.base
            self.query_one('#base', textual.widgets.Static).update(self.parts)

        def watch_path(self, path: Path) -> None:
            if path.is_absolute() and not path.is_relative_to(self.base):
                self.base = path.parent
            self.set_reactive(self.__class__.path, path.relative_to(self.base))
            self.query_one('#path', textual.widgets.Input).value = str(self.path)

    class AskFilename(AskDirectory):
        CSS = '''AskFilename DirectoryTree { height: auto; max-height: 50vh; margin: 1 0; }'''
        DirOnlyTree = textual.widgets.DirectoryTree

        def on_directory_tree_directory_selected(self, evt: typing.Any) -> None:
            self.action_rebase(evt.path)

        def on_directory_tree_file_selected(self, evt: DirOnlyTree.FileSelected) -> None:
            self.path = Path(evt.path)

    class Tree(textual.widgets.Tree):
        ICON_NODE_EXPANDED = '📂 '
        ICON_NODE = '📁 '
        ICON_FILE = '📄 '
        WIDE_CHAR = re.compile(r'''     # two column charactors
            [\u1100-\u115F] |           # Hangul Jamo
            [\u2E80-\u9FFF] |           # CJK
            [\uA960-\uA97F] |           # Korean Extend-A
            [\uAC00-\uD7AF] |           # Hangul Syllables
            [\uF900-\uFAFF] |           # CJK compatible
            [\uFF00-\uFFEF]             # Alnum + Symbol
        ''')
        SIZE_WIDTH = 9                  # xxx.xx xx
        TIME_WIDTH = 19                 # xxxx-xx-xx xx:xx:xx
        guide_depth = 3
        auto_expand = False

        def get_indent(self, node) -> int:
            depth = 0
            while node := node.parent:
                depth += 1
            return depth * self.guide_depth

        def get_length(self, label) -> int:
            return len(label) + len(self.WIDE_CHAR.findall(str(label)))

        def render_label(self, node, base_style, style):
            label = node.label.copy()
            label.stylize(style)
            label = label.assemble((
                self.ICON_NODE_EXPANDED if node.is_expanded else self.ICON_NODE,
                base_style + textual.widgets._tree.TOGGLE_STYLE
            ) if node.allow_expand else (self.ICON_FILE, base_style), label)
            with suppress(AttributeError, TypeError, AssertionError):
                sstr, tstr = node.data[1:]
                width = self.size.width
                indent = self.get_indent(node)
                namelen = width - indent - self.SIZE_WIDTH - self.TIME_WIDTH - 4
                assert namelen > 10
                textlen = self.get_length(label)
                if textlen > namelen:
                    label = label[:namelen - 3] + '...'
                elif textlen < namelen:
                    label.pad_right(namelen - textlen)
                label += f' {sstr:>{self.SIZE_WIDTH}}'
                label += f' {tstr:>{self.TIME_WIDTH}}'
            return label


class SnapTUI(textual.app.App, UIMixin, TUIMixin):
    '''Terminal UI by textual'''
    CSS = '''
        Screen {
            layout: grid;
            grid-size: 2;
            grid-rows: auto auto 1fr auto;
            grid-columns: 3fr 4fr;
        }

        ModalScreen {
            align: center middle;
            Grid {
                padding: 1 2;
                grid-size: 2;
                grid-gutter: 1;
                grid-rows: auto;
                grid-columns: 1fr auto;
            }
        }

        * { scrollbar-size-vertical: 1; }

        Label {
            height: 100%;
            content-align: left middle;
        }

        .border { border: round $primary; }

        .row2 { row-span: 2; }

        .col2 { column-span: 2; }

        .flat {
            padding: 0;
            margin: 0 -1;
            height: 1 !important;
            border: none !important;
        }

        .hide { display: none; }

        .fold * { display: none; }

        .btns {
            height: 3;
            Button {
                width: 1fr;
                margin: 0 1;
            }
        }

        #path {
            padding: 0 1;
            Grid {
                height: 3;
                grid-size: 4;
                grid-columns: auto 1fr auto auto;
                Button:last-child { margin-left: 1; }
            }
        }

        #opts {
            max-height: 26;
            grid-size: 2;
            grid-rows: auto;
            grid-columns: auto 1fr;
            padding-left: 1;
            overflow-y: auto;
            Label { padding-right: 1; }
            Switch, RadioButton { width: 1fr; }
        }

        #snap DataTable { height: 1fr; margin: 0 1 1 1; }

        #list {
            margin-left: 1;
            Tree { margin: 0 1 1 1; }
            Static { margin: 0 1; width: auto; }
        }

        #logs {
            grid-size: 2;
            grid-gutter: 1;
            grid-columns: auto 1fr;
            Grid {
                height: 1;
                grid-size: 2;
                grid-columns: auto;
                #minus { display: none; }
                &.expand {
                    grid-size: 1;
                    grid-rows: 1fr auto;
                    #minus { display: block; }
                }
            }
            RichLog { height: 1; overflow-y: auto; }
            ProgressBar Bar { width: 1fr; padding-right: 1; }
        }
    '''
    TITLE = ' '.join(APPINFO[:2])
    SUB_TITLE = ' '.join(APPINFO[2:])
    AUTO_FOCUS = ''
    BINDINGS = [
        textual.binding.Binding(
            key='question_mark',
            action='show_help_panel',
            description='Show help screen',
            key_display='?'
        ),
        ('q', 'quit', 'Quit the app'),
        ('d', 'toggle_dark', 'Toggle dark mode'),
    ]

    def __init__(self, css: list[Path] | None = None, *a, **k) -> None:
        if css:
            super().__init__(css_path=[str(c) for c in css], watch_css=True)
        else:
            super().__init__()
        UIMixin.__init__(self, *a, **k)
        self.sctx: list[str] = ['', '']
        self.dirs: dict[str, typing.Any] = {}

    def __getitem__(self, key: str) -> textual.widget.Widget: return self.query_one(key)

    def compose(self) -> textual.app.ComposeResult:
        yield textual.widgets.Header(show_clock=True)
        with textual.containers.Vertical(id='path', classes='border col2') as frame:
            frame.border_title = self('path')
            for key in ('sdir', 'bdir'):
                yield textual.containers.Grid(
                    textual.widgets.Label(self(key)),
                    textual.widgets.Input(str(self.brok[key]), id=key),
                    textual.widgets.Button(self('select'), id=f'select-{key}', variant='warning'),
                    textual.widgets.Button(self('browse'), id=f'browse-{key}'),
                )
        with textual.containers.Grid(id='opts', classes='border') as frame:
            frame.border_title = self('opts')
            yield textual.widgets.Label(self('lang'))
            yield textual.widgets.Select.from_values(
                self.langs, id='lang', value=self.brok.lang, allow_blank=False
            )
            for key in ('watch', 'wintv', 'sched', 'sintv', 'bcnt', 'port', 'proc'):
                val = self.brok[key]
                yield textual.widgets.Label(self(key), id=f'l{key}')
                if isinstance(val, bool):
                    yield textual.widgets.RadioButton(self(('off', 'on')[val]), id=key, value=val)
                elif isinstance(val, int):
                    yield textual.widgets.Input(id=key, value=str(val), type='integer')
                else:
                    yield textual.widgets.Input(id=key, value=str(val))
        with textual.containers.Vertical(id='list', classes='border row2'):
            yield textual.widgets.Static(id='pimg')
            yield self.Tree('', data=('', '', ''), id='tree')
            with textual.containers.Horizontal(classes='btns'):
                for key in ('restore', 'export', 'delete'):
                    yield textual.widgets.Button(self(key), id=key)
        with textual.containers.Vertical(id='snap', classes='border'):
            with textual.widgets.DataTable(id='table', cursor_type='row') as table:
                self.ncol = table.add_column('', key='name')
                table.add_column(self('type'), key='type', width=8)
                table.add_column(self('size'), key='size', width=9)
            with textual.containers.Horizontal(classes='btns'):
                yield textual.widgets.Button(self('create'), id='create')
                yield textual.widgets.Button(self('manual'), id='toggle')
        with textual.containers.Grid(id='logs', classes='col2'):
            with textual.containers.Grid():
                yield textual.widgets.Static('-', id='minus')
                yield textual.widgets.Static('+', id='plus')
            yield textual.widgets.ProgressBar(id='pbar', total=1, show_eta=False, classes='hide')
            yield textual.widgets.RichLog(id='slog', highlight=True, max_lines=99, wrap=True)
        yield textual.widgets.Footer()

    def slog(self, *a, **k) -> None:
        '''Display message on RichLog'''
        self.query_one('#slog', textual.widgets.RichLog) \
            .write(' '.join([strftime(fmt='[%X]'), *map(str, a)]), **k)

    def set_state(self, w: str | textual.widget.Widget, enable: typing.Any) -> bool:
        '''Enable or disable a widget'''
        if isinstance(w, str):
            w = self[w]
        w.disabled = not enable
        return bool(enable)

    def sync_snaplist(self, force: bool = False) -> None:
        '''Update snapshots in datatable'''
        table = self.query_one('#snap #table', textual.widgets.DataTable)
        if force:
            table.clear()
        old, new = [rkey.value for rkey in table.rows if rkey.value], list(self.brok.snaps)
        for pstr in (p for p in old if p not in new):
            table.remove_row(pstr)
        for pstr in (p for p in new if p not in old):
            snap = self.brok.snaps[pstr]
            size = size_format(snap.size)
            stype = self(snap.type)
            table.add_row(snap.name or snap.path.name, stype, size, key=pstr)
        header = table.columns[self.ncol]
        if self.brok.snaps:
            header.label = RichText(f'{len(self.brok.snaps)}/{self.brok.bcnt} {self("snaps")}')
        else:
            header.label = RichText('')

    def sync_process(self, auto: bool | None = None) -> None:
        '''Update process name and button style after optional toggle'''
        if auto is not None:
            self.brok.toggle_mode(auto)
        if isinstance(self.brok.start, bool) or not self.brok.proc:
            t, b, p = self('stop' if self.brok.start else 'start'), 'primary', 'warning'
        else:
            t, b, p = self('manual'), 'success' if self.brok.start else 'warning', 'foreground'
        self.query_one('#toggle', textual.widgets.Button).label = t
        self.query_one('#toggle', textual.widgets.Button).variant = b
        self['#proc'].styles.color = self['#lproc'].styles.color = getattr(self.current_theme, p)

    def sync_buttons(self) -> None:
        '''Update button states'''
        self.set_state('#browse-sdir', self.brok.sdir.is_dir())
        self.set_state('#browse-bdir', self.brok.bdir.is_dir())
        for widget in self['#list .btns'].children:
            self.set_state(widget, self.sctx[0])
        btn = self.query_one('#restore', textual.widgets.Button)
        btn.variant = 'warning' if self.brok.start > 1 else 'default'

    def action_slog_height(self, val: int) -> None:
        slog = self.query_one('#slog', textual.widgets.RichLog)
        height = slog.styles.height.value if slog.styles.height else 1
        if val > 0:
            h = max(1, min(height + 1, len(slog.lines)))
            self['#logs Grid'].styles.height = self['#slog'].styles.height = h
            self['#logs Grid'].classes = 'expand'
            self['#logs'].refresh(layout=True)
        elif val < 0:
            h = max(1, height - 1)
            self['#logs Grid'].styles.height = self['#slog'].styles.height = h
            self['#logs Grid'].classes = 'expand' if h > 1 else ''

    def action_collapse(self, w: str | textual.widget.Widget) -> None:
        if isinstance(w, str):
            w = self[w]
        if w.has_class('fold'):
            w.border_title = self(w.id)
            w.border_subtitle = ''
        elif w.id == 'path':
            w.border_title = f'SDIR:{self.brok.sdir}'
            w.border_subtitle = f'BDIR:{self.brok.bdir}'
        elif w.id == 'opts':
            w.border_title, w.border_subtitle = (
                f'LANG:{self.brok.lang}'
                f' WATCH:{self.brok.watch and self.brok.wintv or "OFF"}'
                f' SCHED:{self.brok.sched and self.brok.sintv or "OFF"}',
                f'BCNT:{self.brok.bcnt} PORT:{self.brok.port} PROC:{self.brok.proc}'
            )
        w.toggle_class('fold')

    def on_mount(self) -> None:
        self.sync_buttons()
        self.set_interval(1, self.sync_process)
        self.brok.on_snaps(self.sync_snaplist)
        self.slog(self('ready'))

    def on_unmount(self) -> None:
        self.brok.config.path.name and self.brok.config.dump(self.brok.config.path)

    def on_key(self, evt: textual.events.Key) -> None:
        wid = getattr(self.focused, 'id', None)
        if wid == 'table':
            if evt.key == 'escape':
                typing.cast(textual.widgets.DataTable, self.focused).cursor_coordinate \
                    = textual.coordinate.Coordinate(0, 0)
            elif evt.key == 'f5':
                self.brok.on_snaps(True)
        elif wid == 'tree' and evt.key == 'escape':
            self.sctx[1] = ''
            self.on_preview()
            typing.cast(textual.widgets.Tree, self.focused).unselect()
        elif wid == 'proc' and evt.key == 'enter':
            self.sync_process(True)
        elif wid == 'slog' and evt.character in ['+', '=', '-', '_']:
            self.action_slog_height(1 if evt.character in '+=' else -1)
        elif wid and evt.key == 'escape':
            self.action_hide_help_panel()

    @textual.on(textual.events.Click, '#path, #opts, #pimg, #plus, #minus, #lproc')
    def on_click(self, evt: textual.events.Click) -> None:
        if self.screen != self.default_screen or evt.widget is None:
            return
        if evt.widget.id in ['path', 'opts'] and not evt.y:
            self.action_collapse(evt.widget)
        elif evt.widget.id == 'pimg':
            evt.chain > 1 and self.pctx.image and self.pctx.image.show()
        elif evt.widget.id == 'minus':
            self.action_slog_height(-1)
        elif evt.widget.id == 'plus':
            self.action_slog_height(+1)
        elif evt.widget.id == 'lproc':
            self.sync_process(True)

    @textual.on(textual.widgets.Input.Changed)
    @textual.on(textual.widgets.Select.Changed)
    @textual.on(textual.widgets.Switch.Changed)
    @textual.on(textual.widgets.RadioButton.Changed)
    def on_config(self, evt: textual.message.Message) -> None:
        '''Sync between UI and config data'''
        if self.screen != self.default_screen:
            return
        widget = typing.cast(textual.widgets.RadioButton, evt.control)
        key = widget.id
        try:
            old, new = self.brok[key], getattr(evt, 'value', self.brok[key])
            if str(old) == str(new):
                return
            self.brok[key] = new
            val = self.brok[key]
            if key == 'lang':
                self.refresh(recompose=True)  # await self.wait_for_refresh()
                self.call_later(self.sync_snaplist)
                self.call_later(self.sync_process)
            elif key == 'proc':
                self.sync_process(True)
            elif key == 'watch':
                widget.label = 'ON' if val else 'OFF'
                self.set_state('#wintv', val)
            elif key == 'sched':
                widget.label = 'ON' if val else 'OFF'
                self.set_state('#sintv', val)
            self.slog(f'{self(key)} = {val}')
        except Exception as e:
            self.slog(e)
        finally:
            if isinstance(val := self.brok[key], bool):
                widget.value = val
            else:
                typing.cast(textual.widgets.Input, widget).value = str(val)

    @textual.on(textual.events.Resize)
    def on_preview(self, e: textual.events.Resize | Image.Image | Path | bool = False) -> None:
        '''Preview image of snapshot specified by SnapConfig.preview_filepath'''
        if not RichPixels:
            return
        pimg = self.query_one('#pimg', textual.widgets.Static)
        if isinstance(e, textual.events.Resize):
            if not pimg.content:
                return
        elif not self.pctx.load(e):
            return pimg.update('')
        if typing.TYPE_CHECKING and not self.pctx.image:
            return
        size = self.pctx.fit(
            max(1, self['#tree'].size.width),
            max(1, min(self['#opts'].size.height * 2, self['#list'].size.height))
        )
        if size == self.pctx.size and self.pctx.sized:
            return
        if size == self.pctx.image.size:
            pixel = RichPixels.from_image(self.pctx.image)
        else:
            pixel = RichPixels.from_image(self.pctx.image.resize(size, Image.Resampling.LANCZOS))
        self.pctx.size, self.pctx.sized = size, pixel
        pimg.update(RichAlign.center(pixel))

    @textual.work(thread=True)
    def on_service(self, wid: str, task: typing.Callable[..., Path], *a, **k) -> None:
        '''Run the service in a separate thread'''
        pbar = self.query_one('#pbar', textual.widgets.ProgressBar)
        self.set_state('#' + wid, False)
        ts = time.perf_counter()
        self['#slog'].add_class('hide')
        self['#pbar'].remove_class('hide')
        path = task(*a, **k, log=lambda p, c: pbar.update(progress=c))
        self['#pbar'].add_class('hide')
        self['#slog'].remove_class('hide')
        dt = time.perf_counter() - ts
        self.slog(f'{self(wid)}: {path} ({dt:.2f}s)')
        self.set_state('#' + wid, True)
        self.brok.on_snaps(True)
        self.sync_buttons()

    @textual.work
    async def on_button_pressed(self, evt: textual.widgets.Button.Pressed) -> None:
        if evt.button.id == 'toggle':
            self.sync_process(False)
        elif evt.button.id.startswith('browse-'):
            browse(self.brok[evt.button.id[7:]])
        elif evt.button.id.startswith('select-'):
            key = evt.button.id[7:]
            if path := await self.push_screen_wait(self.AskDirectory(self.brok[key])):
                self.query_one(f'#{key}', textual.widgets.Input).value = str(path)
        elif evt.button.id == 'create':
            self.on_service(evt.button.id, self.brok.create)
        elif evt.button.id == 'restore':
            member = [self.sctx[1]] if self.sctx[1] else []
            message = '\n- '.join(self.sctx[:1] + member)
            if await self.push_screen_wait(self.AskYesNo(self('restore') + '?', message)):
                self.on_service(evt.button.id, self.brok.restore, Path(self.sctx[0]), *member)
        elif evt.button.id == 'export':
            record = Path(self.sctx[0])
            output = Path('~/Downloads') / record.with_suffix('.zip').name
            if path := await self.push_screen_wait(self.AskFilename(output)):
                self.on_service(evt.button.id, self.brok.export, record, path)
        elif evt.button.id == 'delete':
            if await self.push_screen_wait(self.AskYesNo(self('delete') + '?', self.sctx[0])):
                self.on_service(evt.button.id, self.brok.delete, Path(self.sctx[0]))

    @textual.on(textual.widgets.DataTable.RowSelected)
    @textual.on(textual.widgets.DataTable.RowHighlighted)
    def on_select(self, evt: textual.message.Message) -> None:
        if self.screen != self.default_screen:
            return
        path = getattr(typing.cast(textual.widgets.DataTable.RowSelected, evt).row_key, 'value', '')
        if self.sctx[0] == path:
            return
        self.sctx[0] = path
        tree = self.query_one('#list #tree', self.Tree)
        snap = self.brok.snaps.get(self.sctx[0])
        item = self.sctx[1]
        tree.clear()
        tree.root.collapse()
        self.sync_buttons()
        self.on_preview()
        if not snap:
            tree.root.label = self.sctx[1] = ''
            return
        self.dirs.clear()
        parents = {str(p) for p in Path(item).parents[:-1]} if item else set()
        for rel, (_, mtime, rsize, _) in snap.dirs.items():
            head, tail = os.path.split(rel)
            self.dirs[rel] = self.dirs.get(head, tree.root).add(tail, data=(
                rel, size_format(rsize), mtime and strftime(mtime) or ''
            ), expand=rel in parents)
        self.on_tree_node_expanded(parents)
        tree.root.label = f'{snap.fcnt} {self("files")}'
        self.sctx[1] = item if item in snap.flat else ''

    def on_tree_node_expanded(self, evt: textual.widgets.Tree.NodeExpanded | set[str]) -> None:
        snap = self.brok.snaps[self.sctx[0]]
        tree = self.query_one('#list #tree', self.Tree)
        parents = evt if isinstance(evt, set) else {typing.cast(tuple, evt.node.data)[0]}
        for rel in snap.flat:
            head, tail = os.path.split(rel)
            if head not in parents:
                continue
            path, mtime, rsize, dsize = snap.flat[rel]
            rsize, mtime = size_format(rsize), mtime and strftime(mtime) or ''
            node = self.dirs.get(head, tree.root).add_leaf(tail, data=(rel, rsize, mtime))
            if rel == self.sctx[1]:
                self.call_after_refresh(tree.move_cursor, node)
            with suppress(Exception):
                assert rel == self.brok.pimg and path.is_file()
                self.on_preview(path)

    def on_tree_node_selected(self, evt: textual.widgets.Tree.NodeSelected) -> None:
        self.sctx[1] = rel = typing.cast(tuple, evt.node.data)[0]
        if not self.brok.pimg:
            return
        snap = self.brok.snaps[self.sctx[0]]
        if rel not in snap.flat:  # dirs
            pimg = str(Path(rel) / self.brok.pimg)
            if pimg not in snap.flat:
                return
            rel = pimg
        path = snap.flat[rel][0]
        if rel.endswith(self.brok.pimg) and path.is_file():
            self.on_preview(path)


class SnapGUI(ttk.Window, UIMixin):
    '''Graphical UI by tkinter and ttkbootstrap'''
    def __init__(self, *a, **k) -> None:
        icodata = self.init_icon()
        success = awareness()           # before root rendered
        super().__init__(
            ' '.join(APPINFO), 'yeti', iconphoto=icodata[0],
            high_dpi=not success, on_close=self.on_destroy
        )
        success and self.set_wndproc()  # after window created
        visible = bool(k.pop('visible', True))
        UIMixin.__init__(self, *a, **k)

        self.tray = Icon(APPINFO[0], icodata[1], ' '.join(APPINFO[:2]), self.init_menu())
        self.vars: dict[str, ttk.Variable] = {}
        self.sctx: dict[str, tuple] = {}
        self.emoji = {}
        self.visible = not visible
        for key in self.brok.__aliases__:
            val = self.brok[key]
            self.vars[key] = {
                bool: ttk.BooleanVar, int: ttk.IntVar
            }.get(type(val), ttk.StringVar)(self, name=key, value=val)
            self.vars[key].trace_add('write', self.on_config)

        self.init_widgets()
        self.on_render()
        self.on_visible(visible)

    def _set_app_user_model_id(self) -> None:
        '''Override ttkbootstrap.window.App._set_app_user_model_id'''
        if not WINDOWS:
            return
        with suppress(Exception):
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APPINFO[0])

    def __getitem__(self, key: str) -> typing.Any: return self.nametowidget(key)

    def init_icon(self, path: str | Path = ICOFILE) -> tuple[str, Image.Image]:
        try:
            ico = Image.open(path := abspath(path)).copy()
        except Exception:
            ico = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
            ImageDraw.Draw(ico).rounded_rectangle((0, 0, 63, 63), radius=16, fill='#E99002FF')
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
                path = Path(f.name)
                ico.save(f)
                atexit.register(lambda: path.unlink(missing_ok=True))
        return str(path), ico

    def init_menu(self) -> list[MenuItem]:
        def edit(key): return lambda *_: self.safe(self.on_visible, key)
        def gval(key): return lambda *_: self.brok[key]
        def eval(key, val): return lambda *_: self.brok[key] == val
        def sval(key, val): return lambda *_: self.safe(self.vars[key].set, val)
        def arun(key, val): return lambda *_: self.safe(getattr(self, 'on_' + key), val)
        for cap in ('menu', 'menu radio', 'notification', 'default action'):
            if getattr(Icon, f'HAS_{cap.replace(" ", "_").upper()}', None) is False:
                logger.warning(f'Icon {cap} not supported')
        return [
            MenuItem(
                lambda _: self('show'), lambda: self.safe(self.on_visible, True),
                default=True, enabled=lambda _: not self.visible
            ),
            MenuItem(lambda _: self('opts'), Menu(
                MenuItem(lambda _: self('lang'), Menu(lambda: [
                    MenuItem(lang, sval('lang', lang), checked=eval('lang', lang), radio=True)
                    for lang in self.langs
                ])),
                MenuItem(
                    lambda _: self('watch'), checked=gval('watch'),
                    action=lambda _, item: self.safe(self.vars['watch'].set, not item.checked)
                ),
                MenuItem(lambda _: f'{self("wintv")}: {self.brok.wintv}s', Menu(*[
                    MenuItem(f'{val}s', sval('wintv', val), checked=eval('wintv', val), radio=True)
                    for val in (10, 20, 30, 40, 50)
                ]), enabled=gval('watch')),
                MenuItem(
                    lambda _: self('sched'), checked=gval('sched'),
                    action=lambda _, item: self.safe(self.vars['sched'].set, not item.checked)
                ),
                MenuItem(lambda _: f'{self("sintv")}: {self.brok.sintv // 60}m', Menu(*[
                    MenuItem(f'{val}s', sval('sintv', val), checked=eval('sintv', val), radio=True)
                    for val in (300, 600, 900, 1200, 1500)
                ]), enabled=gval('sched')),
                MenuItem(lambda _: f'{self("bcnt")}: {self.brok.bcnt}', Menu(*[
                    MenuItem(f'{val}', sval('bcnt', val), checked=eval('bcnt', val), radio=True)
                    for val in (10, 30, 50, 70, 90)
                ])),
                MenuItem(lambda _: f'{self("knew")}: {self.brok.knew}', edit('opts.!knew')),
                MenuItem(lambda _: f'{self("ktog")}: {self.brok.ktog}', edit('opts.!ktog')),
                MenuItem(lambda _: f'{self("kdel")}: {self.brok.kdel}', edit('opts.!kdel')),
                MenuItem(lambda _: f'{self("proc")}: {self.brok.proc}', edit('opts.pname')),
            )),
            MenuItem(lambda _: self('refresh'), lambda icon: icon.update_menu()),
            Menu.SEPARATOR,
            MenuItem(lambda _: self(
                'manual' if not isinstance(self.brok.start, bool) and self.brok.proc
                else 'stop' if self.brok.start else 'start'
            ), lambda: self.after(0, self.sync_process, False)),
            MenuItem(lambda _: self('create'), self.on_create),
            *[
                MenuItem(lambda _, act=act: self(act), Menu(lambda *_, act=act: [
                    MenuItem(f'{i:2d}: {snap.path.stem}', arun(act, str(snap.path)))
                    for i, snap in enumerate(self.brok.snaps.values(), 1)
                ])) for act in ('restore', 'export', 'delete')
            ],
            Menu.SEPARATOR,
            MenuItem(lambda _: self('exit'), self.on_destroy),
        ]

    def init_path(self, P: int = 10) -> ttk.Frame:
        frame = ttk.Frame(self, name='path', padding=(P, P, P, P // 2))
        frame.columnconfigure(1, weight=1)
        for i, key in enumerate(('sdir', 'bdir')):
            def select(v=self.vars[key]) -> None:
                if (val := filedialog.askdirectory(initialdir=str(v.get()))):
                    v.set(val)
            var = self.vars[key]
            for j, elem in enumerate([
                ttk.Label(frame, name=key),
                ttk.Entry(frame, textvariable=var),
                ttk.Button(frame, name=f'select#{key}', command=select, bootstyle='warning'),
                ttk.Button(frame, name=f'browse#{key}', command=lambda v=var: browse(v.get())),
            ]):
                elem.grid(row=i, column=j, sticky='ew', padx=P, pady=P)
        return frame

    def init_opts(self, P: int = 10) -> ttk.Frame:
        frame = ttk.Frame(self, name='opts', padding=(P, 0, 0, 0))
        frame.columnconfigure(0, weight=1)
        for i, elem in enumerate([
            ttk.Label(frame, name='lang'),
            ttk.OptionMenu(frame, self.vars['lang'], None, *self.langs, style='outline'),
            ttk.Label(frame, name='watch'),
            ttk.Checkbutton(frame, variable=self.vars['watch'], bootstyle='round-toggle'),
            ttk.Label(frame, name='wintv'),
            ttk.Spinbox(frame, textvariable=self.vars['wintv'], to=99999, width=5, name='wbox'),
            ttk.Label(frame, name='sched'),
            ttk.Checkbutton(frame, variable=self.vars['sched'], bootstyle='round-toggle'),
            ttk.Label(frame, name='sintv'),
            ttk.Spinbox(frame, textvariable=self.vars['sintv'], to=99999, width=5, name='sbox'),
            ttk.Label(frame, name='bcnt'),
            ttk.Spinbox(frame, textvariable=self.vars['bcnt'], to=999, width=5),
            ttk.Label(frame, name='port'),
            ttk.Spinbox(frame, textvariable=self.vars['port'], to=99999, width=5),
            ttk.Label(frame, name='tray'),
            ttk.Checkbutton(frame, variable=self.vars['tray'], bootstyle='round-toggle'),
            ttk.Label(frame, name='knew'),
            ttk.Button(frame, name='!knew', command=lambda: self.on_record('knew')),
            ttk.Label(frame, name='ktog'),
            ttk.Button(frame, name='!ktog', command=lambda: self.on_record('ktog')),
            ttk.Label(frame, name='kdel'),
            ttk.Button(frame, name='!kdel', command=lambda: self.on_record('kdel')),
            ttk.Label(frame, name='succ'),
            ttk.Entry(frame, textvariable=self.vars['succ'], width=15),
            ttk.Label(frame, name='fail'),
            ttk.Entry(frame, textvariable=self.vars['fail'], width=15),
            ttk.Label(frame, name='proc'),
            ttk.Entry(frame, textvariable=self.vars['proc'], width=15, name='pname'),
            ttk.Label(frame, name='pimg'),
            ttk.Entry(frame, textvariable=self.vars['pimg'], width=15),
        ]):
            elem.grid(row=i // 2, column=i % 2, sticky='we'[i % 2], padx=P, pady=P // 2)
        for name in ('knew', 'ktog', 'kdel'):
            text = self.vars[name].get() or 'click to set'
            self[f'opts.{name}'].bind('<Button-1>', lambda e, n=name: self.on_record(n))
            self[f'opts.!{name}'].config(text=text, bootstyle='link')
        self['opts.pname'].bind('<Return>', lambda e: self.sync_process(True))
        self['opts.proc'].bind('<Double-1>', lambda e: self.sync_process(True))
        self.set_state('opts.wbox', self.vars['watch'].get())
        self.set_state('opts.sbox', self.vars['sched'].get())
        return frame

    def init_snap(self, P: int = 10) -> ttk.Frame:
        frame = ttk.Frame(self, name='snap', padding=(P, 0, 0, 0))
        tree = ttk.Treeview(frame, name='tree', columns=['type', 'size'], selectmode='browse')
        tree.column('#0', width=320)
        tree.heading('type', anchor='center')
        tree.column('type', width=100, anchor='center', stretch=False)
        tree.heading('size', anchor='e')
        tree.column('size', width=120, anchor='e', stretch=False)
        tree.bind('<<TreeviewSelect>>', self.on_select)
        tree.bind('<F2>', lambda e: e.widget.selection() and self.on_rename())
        tree.bind('<F5>', lambda e: self.brok.on_snaps(True))
        tree.bind('<Escape>', lambda e: e.widget.selection_set(()))
        tree.bind('<Delete>', lambda e: e.widget.selection() and self.on_delete())
        tree.bind('<Return>', lambda e: e.widget.selection() and self.on_restore())
        tree.bind('<Double-1>', lambda e: browse(next(iter(e.widget.selection()), None)))
        tree.pack(fill='both', expand=True, padx=P, pady=P)
        for elem in [
            ttk.Button(frame, name='create', command=self.on_create),
            ttk.Button(frame, name='!toggle', command=lambda: self.sync_process(False)),
        ]:
            elem.pack(side='left', fill='x', padx=P, pady=P // 2, expand=True)
        return frame

    def init_list(self, P: int = 10) -> ttk.Frame:
        frame = ttk.Frame(self, name='list', padding=(0, 0, P, 0))
        frame.rowconfigure(1, weight=1)
        pimg = ttk.Label(frame, name='!preview', anchor='center', cursor='sizing')
        tree = ttk.Treeview(frame, name='tree', columns=['size', 'mtime'])
        tree.column('#0', width=300)
        tree.heading('size', anchor='e')
        tree.column('size', width=120, anchor='e', stretch=False)
        tree.heading('mtime', anchor='center')
        tree.column('mtime', width=230, anchor='center', stretch=False)
        tree.bind('<<TreeviewSelect>>', self.on_select)
        tree.bind('<<TreeviewOpen>>', lambda e: self.add_leaf({tree.focus()}))
        tree.tag_bind('c', '<<TreeviewOpen>>', lambda e: tree.item(tree.focus(), tags=('o', )))
        tree.tag_bind('o', '<<TreeviewClose>>', lambda e: tree.item(tree.focus(), tags=('c', )))
        tree.tag_configure('d', foreground='grey')
        tree.tag_configure('o', image=self.from_emoji('📂'))
        tree.tag_configure('c', image=self.from_emoji('📁'))
        tree.tag_configure('f', image=self.from_emoji('📄'))
        tree.bind('<Escape>', lambda e: e.widget.selection_set(()))
        tree.grid(row=1, column=0, columnspan=3, sticky='nsew', padx=P, pady=(P // 2, P))
        pimg.grid(row=0, column=0, columnspan=3, sticky='ew', padx=P, pady=(P // 2, P))
        pimg.bind('<Configure>', self.on_preview)
        pimg.bind('<Double-1>', lambda e: self.pctx.image and self.pctx.image.show())
        pimg.grid_remove()
        for i, elem in enumerate([
            ttk.Button(frame, name='restore', command=self.on_restore),
            ttk.Button(frame, name='export', command=self.on_export),
            ttk.Button(frame, name='delete', command=self.on_delete),
        ]):
            frame.columnconfigure(i, weight=1)
            elem.grid(row=2, column=i, sticky='ew', padx=P, pady=P // 2)
        self.sync_buttons()
        return frame

    def init_logs(self, P: int = 10) -> ttk.Frame:
        frame = ttk.Frame(self, name='logs', padding=(P, P // 2, P, P))
        frame.columnconfigure(0, weight=1)
        self.stat = lstat = ttk.Label(frame, name='!stat')
        self.logs = slogs = ScrolledText(frame, padding=P, height=5, autohide=True)
        blogs = ttk.Button(frame, text='<', bootstyle='link', command=self.on_collapse(slogs))
        lstat.grid(row=0, column=0, sticky='ew', padx=P)
        blogs.grid(row=0, column=1, sticky='e', padx=P)
        slogs.grid(row=1, column=0, columnspan=2, sticky='nsew')
        slogs.grid_remove()
        self.set_state(slogs._text, False)
        return frame

    def init_widgets(self) -> None:
        self.rowconfigure(2, weight=1)
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=5)
        self.init_path().grid(row=0, column=0, sticky='ew', columnspan=2)
        self.init_opts().grid(row=1, column=0, sticky='ew')
        self.init_snap().grid(row=2, column=0, sticky='nsew')
        self.init_list().grid(row=1, column=1, sticky='nsew', rowspan=2)
        self.init_logs().grid(row=3, column=0, sticky='ew', columnspan=2)
        self.sync_language()
        threading.excepthook = self.report_callback_exception

    def safe(self, func: typing.Callable, *args) -> None:
        if func is self.safe:
            pass
        elif threading.current_thread() != threading.main_thread():
            self.after(0, func, *args)
        else:
            func(*args)

    def log(self, msg = '', style: str = 'info', tout: int = 8000, hist: bool = False) -> None:
        '''Display message on status label for specified timeout in milliseconds'''
        if msg:
            if style in ['notify', 'warning', 'danger'] and self.tray.visible > self.visible:
                self.tray.notify(msg)
            self.stat.config(bootstyle='info' if style == 'notify' else style, text=str(msg))
        if hist and msg:
            self.set_state(self.logs._text, True)
            self.logs.insert('end', f'[{strftime()}] {msg}\n')
            self.logs.see('end')
            self.set_state(self.logs._text, False)
        if tout:
            if hasattr(self, '_logid'):
                self.after_cancel(self._logid)
            self._logid = self.after(tout, self.log, self('ready'), 'primary', 0)

    def report_callback_exception(self, *args) -> None:  # ty: ignore[incompatible-mutable-override]
        '''override to log exceptions'''
        if isinstance(args[0], threading.ExceptHookArgs):
            msg = f'{self("error")}: {args[0].exc_value}'
            if args[0].thread:
                msg += f' from {args[0].thread.name}'
            logger.exception(msg)
        else:
            msg = f'{self("error")}: {args[1]}'
            super().report_callback_exception(*args)
        self.log(msg, 'danger', hist=True)

    def set_state(self, w: str | tk.Widget, enable: typing.Any) -> bool:
        '''enable or disable a widget'''
        if isinstance(w, str):
            w = self[w]
        w['state'] = 'normal' if enable else 'disabled'
        return bool(enable)

    def set_wndproc(self) -> None:
        '''set window procedure to handle WM_DPICHANGED event'''
        if hasattr(self, '_old_scale'):
            return
        user32, wtypes = ctypes.windll.user32, ctypes.wintypes
        WNDARGS = [wtypes.HWND, wtypes.UINT, wtypes.WPARAM, wtypes.LPARAM]
        user32.SetWindowLongPtrW.argtypes = [wtypes.HWND, ctypes.c_int, ctypes.c_void_p]
        user32.SetWindowLongPtrW.restype = ctypes.c_void_p
        user32.CallWindowProcW.argtypes = [ctypes.c_void_p, *WNDARGS]
        user32.CallWindowProcW.restype = wtypes.LPARAM

        @ctypes.WINFUNCTYPE(wtypes.LPARAM, *WNDARGS)
        def callback(hwnd, msg, wparam, lparam) -> wtypes.LPARAM:
            # FIXME: Fatal Python error: PyEval_RestoreThread: the function must
            # be called with the GIL held, after Python initialization and before
            # Python finalization, but the GIL is released (the current Python
            # thread state is NULL) Python runtime state: initialized
            if msg == 0x02E0 or msg == 0x02E3:  # WM_DPICHANGED[_AFTERPARENT]
                def wrapper(dpi: int) -> None:
                    old, new = self._old_scale, (dpi / 96) or self.winfo_scale(hwnd)
                    with suppress(Exception):
                        if old != new:
                            self.on_dpichange(old, new)
                    self._old_scale = new
                self.after(0, wrapper, ((wparam >> 16) & 0xFFFF + (wparam & 0xFFFF)) // 2)
            return user32.CallWindowProcW(self._old_wndproc, hwnd, msg, wparam, lparam)
        w = self
        while w.master is not None:
            w = w.master
        self._old_scale = self.winfo_scale(w.winfo_id())
        self._old_wndproc = user32.SetWindowLongPtrW(w.winfo_id(), -4, callback)
        self._new_wndproc = callback            # save to avoid gc

    def winfo_scale(self, hwnd: int) -> float:
        '''get window DPI scale factor (1 means 96DPI => 100%)'''
        wtypes = ctypes.wintypes
        with suppress(Exception):
            if swnd := ctypes.windll.user32.GetDpiForWindow(hwnd) / 96:
                return swnd
        with suppress(Exception):
            x, y = wtypes.UINT(), wtypes.UINT()
            mtype = 0                   # MDT_EFFECTIVE_DPI
            flags = wtypes.DWORD(2)     # MONITOR_DEFAULTTONEAREST
            if smon := 0 if ctypes.windll.shcore.GetDpiForMonitor(
                ctypes.windll.user32.MonitorFromWindow(hwnd, flags),
                mtype, ctypes.pointer(x), ctypes.pointer(y)
            ) else ((x.value + y.value) / 2 / 96):
                return smon
        with suppress(Exception):
            if sdev := ctypes.windll.shcore.GetScaleFactorForDevice(0) / 100:
                return sdev
        return 1

    def from_emoji(self, emoji: str) -> ImageTk.PhotoImage:
        '''render unicode icon (text) into tk.PhotoImage'''
        tkfont = font.nametofont('TkDefaultFont', self)
        size = tkfont.metrics()['linespace'] - 2
        for path in map(abspath, [
            '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',
            '/System/Library/Fonts/Apple Color Emoji.ttc',
            '$WINDIR/Fonts/seguiemj.ttf',
            tkfont.actual()['family'],
        ]):
            with suppress(Exception):
                f = ImageFont.truetype(path, size)
                break
        else:
            f = ImageFont.load_default(size)
        if emoji not in self.emoji:
            tmp = Image.new('RGBA', (size * 4, size * 4))
            x1, y1, x2, y2 = ImageDraw.Draw(tmp).textbbox((0, 0), emoji, font=f)
            img = Image.new('RGBA', (max(1, int(x2 - x1)), max(1, int(y2 - y1))))
            ImageDraw.Draw(img).text((-x1, -y1), emoji, font=f, embedded_color=True)
            self.emoji[emoji] = ImageTk.PhotoImage(img)
        return self.emoji[emoji]

    def sync_language(self, widget: typing.Any = None) -> None:
        '''update text of all widgets in root'''
        for name, child in (widget or self).children.items():
            if not name.startswith('!'):
                if child.winfo_class() == 'Treeview':
                    if typing.TYPE_CHECKING:
                        child = typing.cast(ttk.Treeview, child)
                    for column in child['columns']:
                        child.heading(column, text=self(column))
                elif child.winfo_class() in ['TLabel', 'TButton']:
                    child['text'] = self(name.split('#')[0])
            self.sync_language(child)

    def sync_snaplist(self, force: bool = False) -> None:
        '''update snapshots in treeview'''
        tree = self['snap.tree']
        if force:
            tree.delete(*tree.get_children())
            selection = self.sctx.pop('snap.tree', ())
        old, new = tree.get_children(), self.brok.snaps
        tree.delete(*(p for p in old if p not in new))
        for i, (pstr, snap) in enumerate(new.items()):
            stype, size = self(snap.type), size_format(snap.size)
            if pstr in old:
                tree.item(pstr, values=(stype, size))
            else:
                tree.insert('', i, pstr, text=snap.name or snap.path.name, values=(stype, size))
        if force:
            tree.selection_set(tuple(filter(tree.exists, selection)))
        tree.heading('#0', text=f'{len(new)}/{self.brok.bcnt} {self("snaps")}' if new else '')
        self.tray.visible and self.tray.update_menu()

    def sync_process(self, auto: bool | None = None) -> None:
        '''update process name and button style after optional toggle'''
        if auto is not None:
            self.brok.toggle_mode(auto)
        if hasattr(self, '_last_start') and self._last_start is self.brok.start:
            return
        self._last_start = self.brok.start
        self.tray.visible and self.tray.update_menu()
        if isinstance(self.brok.start, bool) or not self.brok.proc:
            t, b, p = self('stop' if self.brok.start else 'start'), 'primary', 'warning'
        else:
            t, b, p = self('manual'), 'success' if self.brok.start else 'warning', 'default'
        self['snap.!toggle'].config(text=t, bootstyle=b)
        self['opts.pname'].config(bootstyle=p)
        self['opts.proc'].config(bootstyle=p)

    def sync_buttons(self) -> None:
        '''update button states'''
        self.set_state('path.browse#sdir', self.brok.sdir.is_dir())
        self.set_state('path.browse#bdir', self.brok.bdir.is_dir())
        snap = self.brok.snaps.get(next(iter(self['snap.tree'].selection()), None))
        for wid in ('restore', 'export', 'delete'):
            self.set_state(f'list.{wid}', snap)
        self['list.restore'].config(bootstyle='warning' if self.brok.start > 1 else 'default')

    def on_dpichange(self, old: float, new: float) -> None:
        for f in map(font.nametofont, font.names(self)):
            f.config(size=int(f.actual()['size'] / old * new))
        self.on_preview(True)

    def on_visible(self, target: str | bool | None = None) -> None:
        '''set or toggle GUI visibility'''
        focus = target if isinstance(target, str) else ''
        visible = not self.visible if isinstance(target, (Icon, type(None))) else bool(target)
        if visible:
            self.deiconify()
            self.lift()
            self.focus_force()
            self.tray.visible = self.brok.tray
            with suppress(KeyError):
                focus and self[focus].focus_set()
        elif self.visible > visible:
            self.tray.visible = True
            self.withdraw()
            self.tray.notify('Program is running in background')
        self.visible = visible
        self.tray.visible and self.tray.update_menu()

    def on_destroy(self, icon: Icon | None = None) -> bool | None:
        '''save config and exit'''
        if icon is None and self.brok.tray:
            self.on_visible(False)
            return False  # prevent exit
        self.brok.config.path.name and self.brok.config.dump(self.brok.config.path)
        self.safe(self.tray.stop)
        icon and self.safe(self.destroy)

    def on_render(self) -> None:
        '''move window to screen center'''
        def interval() -> None:
            self.after(1000, interval)
            self.sync_process()
        interval()
        self.update_idletasks()
        self.place_window_center()
        self.minsize(self.winfo_width(), self.winfo_height())
        self.brok.on_snaps(self.sync_snaplist)
        self.log(tout=1)
        if MACOSYS:
            self.createcommand('tk::mac::ReopenApplication', self.deiconify)
            self.tray.run_detached(lambda icon: setattr(icon, 'visible', self.brok.tray))
        else:
            threading.Thread(target=self.tray.run, args=(
                lambda icon: setattr(icon, 'visible', self.brok.tray),
            ), daemon=True).start()

    def on_collapse(self, e: tk.Widget, vertical: bool = True) -> typing.Callable[[], None]:
        '''collapse the widget vertically or horizontally'''
        def wrapper() -> None:
            v = -1 if e.winfo_viewable() else 1
            e.grid_remove() if v == -1 else e.grid()
            W, H = self.winfo_width(), self.winfo_height()
            w, h = e.winfo_reqwidth(), e.winfo_reqheight()
            self.geometry(f'{W}x{H + v * h}' if vertical else f'{W + v * w}x{H}')
        return wrapper

    def on_record(self, name: typing.Literal["knew", "ktog", "kdel"]) -> None:
        '''record hotkey and update config'''
        def wrapper(btn) -> None:
            self.set_state(btn, False)
            btn.config(text='esc to cancel')
            self.vars[name].set(self.brok.on_hotkey(name, log=lambda t: btn.config(text=t)))
            btn.config(text=self.vars[name].get() or 'click to set')
            self.set_state(btn, True)
        btn = self[f'opts.!{name}']
        if str(btn['state']) == 'disabled':
            return
        threading.Thread(target=wrapper, name='record-hotkey', args=(btn,), daemon=True).start()

    def on_config(self, key: str, *_) -> None:
        '''sync between UI and config data'''
        try:
            old, new = self.brok[key], self.vars[key].get()
            if str(old) == str(new):                                    # avoid recursive call
                return
            self.brok[key] = new
            val = self.brok[key]                                        # value maybe formatted
            if key == 'lang':
                self._last_start = None                                 # clear cache
                self.sync_snaplist(True)
                self.sync_language()
                self.sync_process()
                self.log(tout=1)
            elif key == 'proc':
                self.sync_process(True)
            elif key == 'watch':
                self.set_state('opts.wbox', val)
            elif key == 'sched':
                self.set_state('opts.sbox', val)
            elif key in ['sdir', 'bdir']:
                self.sync_buttons()
            elif key == 'tray':
                self.tray.visible = val
            self.tray.visible and self.tray.update_menu()
            self.log(f'{self(key)} = {val}', hist=True)
        except Exception as e:
            self.log(e, 'danger', hist=True)
        finally:
            self.after(50, lambda: self.vars[key].set(self.brok[key]))  # sync back to UI

    def add_leaf(self, parents: set[str]) -> None:
        snap = self.brok.snaps[self['snap.tree'].selection()[0]]
        tree = self['list.tree']
        for rel in snap.flat:
            head, tail = os.path.split(rel)
            if head not in parents:
                continue                # lazy loading
            if tree.exists(head + '.dummy'):
                tree.delete(head + '.dummy')
            if tree.exists(rel):
                break                   # already loaded
            path, mtime, rsize, dsize = snap.flat[rel]
            rsize, mtime = size_format(rsize), mtime and strftime(mtime) or ''
            tree.insert(head, 'end', id=rel, text=tail, values=(rsize, mtime), tags=('f', ))
            with suppress(Exception):
                assert rel == self.brok.pimg and path.is_file()
                self.on_preview(path)

    def on_select(self, e: tk.Event) -> None:
        '''handle treeview select event'''
        widget = typing.cast(ttk.Treeview, e.widget)
        name = widget.winfo_pathname(widget.winfo_id())[1:]
        if widget.selection() == self.sctx.get(name):
            return
        selection = self.sctx[name] = widget.selection()
        if name == 'snap.tree':
            tree = typing.cast(ttk.Treeview, self['list.tree'])
            snap = self.brok.snaps.get(next(iter(selection), None))
            item = set(tree.selection())
            tree.delete(*tree.get_children())
            self.sctx.pop('list.tree', None)
            self.on_preview(getattr(snap, 'view', False))
            self.sync_buttons()
            if not snap:
                return tree.heading('#0', text='')
            parents = item | {str(p) for i in item for p in Path(i).parents[:-1]}
            for rel, (nfile, mtime, rsize, _) in snap.dirs.items():
                head, tail = os.path.split(rel)
                tree.insert(head, 'end', id=rel, text=tail, values=(
                    size_format(rsize), mtime and strftime(mtime) or ''
                ), open=rel in parents, tags=('co'[rel in parents], ))
                nfile and tree.insert(rel, 'end', id=rel + '.dummy', tags=('d', ))
            self.add_leaf(parents)
            tree.heading('#0', text=f'{snap.fcnt} {self("files")}')
            tree.selection_set(tuple(filter(tree.exists, item)))
        elif name == 'list.tree':
            snap = self.brok.snaps[self['snap.tree'].selection()[0]]
            for rel in selection if self.brok.pimg else []:
                if rel not in snap.flat:  # dirs
                    pimg = str(Path(rel) / self.brok.pimg)
                    if pimg not in snap.flat:
                        continue
                    rel = pimg
                path = snap.flat[rel][0]
                if rel.endswith(self.brok.pimg) and path.is_file():
                    self.on_preview(path)
                    break
            else:
                if not selection:
                    self.on_preview(snap.view)

    def on_resize(self) -> None:
        if typing.TYPE_CHECKING and not self.pctx.image:
            return
        pimg = self['list.!preview']
        size = self.pctx.fit(
            max(1, self['list.tree'].winfo_width() - 4),
            max(1, min(self['opts'].winfo_height(), self['list'].winfo_height() / 2))
        )
        if size == self.pctx.size and self.pctx.sized:  # no change
            return
        if size == self.pctx.image.size:                # show origin
            tkimg = ImageTk.PhotoImage(self.pctx.image)
        else:                                           # thumbnail
            tkimg = ImageTk.PhotoImage(self.pctx.image.resize(size, Image.Resampling.LANCZOS))
        self.pctx.size, self.pctx.sized = size, tkimg   # avoid garbage collection
        pimg.config(image=tkimg)

    def on_preview(self, e: tk.Event | Image.Image | Path | bool = False) -> None:
        '''preview image of snapshot specified by SnapConfig.preview_filepath'''
        pimg = self['list.!preview']
        if isinstance(e, tk.Event):
            if not pimg.grid_info():
                return
        elif not self.pctx.load(e):
            if hasattr(self, '_prvid'):
                self.after_cancel(self._prvid)
            return pimg.grid_remove()
        else:
            pimg.grid()
        if hasattr(self, '_prvid'):
            self.after_cancel(self._prvid)
        self._prvid = self.after(50, self.on_resize)

    def on_service(self, widget: str, task: typing.Callable[..., Path], *a, **k) -> None:
        '''run the service in a separate thread'''
        def wrapper(title: str = widget.split('.')[-1]) -> None:
            self.log(f'{self(title)}', 'notify')
            self.set_state(widget, False)
            ts = time.perf_counter()
            path = task(*a, **k, log=lambda p, c: self.log(f'{c:7.2%} {p}', tout=0))
            dt = time.perf_counter() - ts
            self.set_state(widget, True)
            self.log(f'{self(title)}: {path} ({dt:.2f}s)', 'notify', hist=True)
            self.brok.on_snaps(True)
            if 'create' not in widget and 'delete' not in widget:
                self.sync_buttons()
        threading.Thread(target=wrapper, name=widget, daemon=True).start()

    def on_create(self) -> None:
        '''create a manual snapshot'''
        self.on_service('snap.create', self.brok.create)

    def on_restore(self, record: str | None = None) -> None:
        '''restore the selected snapshot'''
        if self.brok.start > 1:
            self.log('It is UNSAFE to restore snapshots when game is running!', 'danger')
        record = record or self['snap.tree'].selection()[0]
        member = self['list.tree'].selection()
        message = '\n- '.join([record, *member[:10]])
        if len(member) > 10:
            message += f'\nand {len(member) - 10} more paths'
        if messagebox.askyesno(self('restore') + '?', message, icon='warning'):
            self.on_service('list.restore', self.brok.restore, record, *member)

    def on_export(self, record: str | Path | None = None) -> None:
        '''export the selected snapshot'''
        record = Path(record or self['snap.tree'].selection()[0])
        if path := filedialog.asksaveasfilename(
            defaultextension='.zip', initialdir='~/Downloads', initialfile=record.stem
        ):
            self.on_service('list.export', self.brok.export, record, path)

    def on_delete(self, record: str | None = None) -> None:
        '''delete the selected snapshot'''
        record = record or self['snap.tree'].selection()[0]
        if messagebox.askyesno(self('delete') + '?', record, icon='warning'):
            self.on_service('list.delete', self.brok.delete, record)

    def on_rename(self, record: str | None = None) -> None:
        '''rename the selected snapshot'''
        snap = self.brok.snaps.get(record or self['snap.tree'].selection()[0])
        if snap and snap.path and (name := simpledialog.askstring(
            self('rename'), snap.path.name + (f'\n - {snap.name}' if snap.name else '')
        )) not in (None, snap.name):
            with self.brok._mutex:
                snap.name = name
                snap.dump(snap.path)
            self['snap.tree'].item(str(snap.path), text=snap.name or snap.path.name)


def find_mods(root: Path, gid: int = 0) -> dict[int, list[tuple[int, float, str, int, Path]]]:
    '''Search mods under root and filter by optional game id'''
    gstr = gid and str(gid) or ''
    mods, cache = {}, {}
    for acf in root.parent.glob('appworkshop_*.acf'):
        with suppress(Exception), open(acf, encoding='utf-8') as f:
            cache.update(json.loads(re.sub(r'"(\d+)"(?!:)', lambda m: m.group(1), re.sub(
                r'([}"])(\s*)(["{])', lambda m: m.expand(
                    f'\\1{":" if "{" in m.group() or "\n" not in m.group() else ","}\\3'
                ), '{' + f.read() + '}'
            )))['AppWorkshop']['WorkshopItemsInstalled'])
    for game in root.iterdir() if root.is_dir() else []:
        if not game.is_dir() or not game.name.isdigit() or (gstr and gstr != game.name):
            continue
        mods[int(game.name)] = lst = []
        for workshop in game.iterdir():
            if not workshop.is_dir() or not workshop.name.isdigit():
                continue
            wid = int(workshop.name)
            for mod in workshop.glob('**/*.zip'):
                st = mod.stat()
                lst.append((wid, st.st_mtime, mod.stem, st.st_size, mod))
            for mod in workshop.glob('mods/*'):
                if not mod.is_dir():
                    continue
                if workshop.name in cache:
                    size = cache[workshop.name]['size']
                    mtime = cache[workshop.name]['timeupdated']
                else:
                    size = tree_stat(mod, 0, 'size', lambda a, b: a + b)
                    mtime = mod.stat().st_mtime
                lst.append((wid, mtime, mod.name, size, mod))
    if not mods:
        if not gid:
            logger.warning(f'No workshops under {root}')
        else:
            logger.warning(f'No workshops under {root} for game {gid}')
    return mods


def steam_cmd(cmd: Path, yes: bool = False, ext: str = ('.sh', '.exe')[WINDOWS]) -> Path | None:
    '''
    Validate SteamCMD executable or download and install if not found.

    Args:
        cmd (Path): path to steamcmd.exe or steamcmd.sh
        yes (bool): assume answer "yes" to any prompts

    Returns:
        Path: path to installed SteamCMD executable
        None: not found or install failed
    '''
    if cmd.is_file() and 'version' in exec_result(cmd, '--help').lower():
        return cmd
    if not yes and input(
        f'SteamCMD not found: install to {cmd.parent}?\n'
        'About 700KB to download and 100MB after installed\nY/[N]: '
    ).lower() != 'y':
        return logger.error(f'Invalid SteamCMD: {cmd}')
    suffix = {'Darwin': '_osx.tar.gz', 'Linux': '_linux.tar.gz'}.get(platform.system(), '.zip')
    cmd = cmd.parent / f'steamcmd{ext}'
    try:
        path, msg = urllib.request.urlretrieve(
            f'https://steamcdn-a.akamaihd.net/client/installer/steamcmd{suffix}',
            cmd.parent.mkdirp() / f'steamcmd{suffix}'
        )
        logger.info(msg.as_string().strip())
        shutil.unpack_archive(path, cmd.parent)
        logger.warning('It may take a few minutes to setup SteamCMD...')
        lprint(line_buffer(cmd, '--help'))
        return cmd
    except Exception:
        cmd.unlink(missing_ok=True)
        logger.exception('Install SteamCMD failed')


def steam_post(api: str, data: dict, timeout: int = 3) -> dict:
    with urllib.request.urlopen(
        urllib.parse.urljoin('https://api.steampowered.com', api),
        urllib.parse.urlencode(data).encode(), timeout=timeout
    ) as rep:
        data = json.load(rep)['response']
        assert data['result'] == 1
        return data


def local_link(path: str | Path, title: typing.Any = None) -> str:
    '''Generate markup for local files or folders'''
    return f'[link={abspath(path).as_uri()}]{title or path}[/link]'


def steam_link(id: int, title: typing.Any = None) -> str:
    '''Generate markup for steam collection / workshop page'''
    return f'[link=https://steamcommunity.com/sharedfiles/filedetails/?id={id}]{title or id}[/link]'


def query_wids(*ids: int) -> typing.Iterator[int]:
    '''Query steam workshop ids from collection id'''
    if not ids:
        return
    req = {'collectioncount': len(ids)}
    for i, cid in enumerate(ids):
        req[f'publishedfileids[{i}]'] = cid
    rep = steam_post('ISteamRemoteStorage/GetCollectionDetails/v1', req)
    for collection in rep['collectiondetails']:
        cid = int(collection['publishedfileid'])
        if collection['result'] != 1:  # not a CollectionID
            yield cid
        else:
            wids = [i['publishedfileid'] for i in collection['children'] if i['filetype'] == 0]
            logger.info(f'Found collection {steam_link(cid)} containing {len(wids)} workshops')
            yield from map(int, wids)


def query_gids(*ids: int) -> typing.Iterator[tuple[int, int]]:
    '''Query steam game id from workshop id'''
    if not ids:
        return
    req = {'itemcount': len(ids)}
    for i, wid in enumerate(ids):
        req[f'publishedfileids[{i}]'] = wid
    rep = steam_post('ISteamRemoteStorage/GetPublishedFileDetails/v1', req)
    assert rep['resultcount'] == req['itemcount']
    for workshop in rep['publishedfiledetails']:
        wid = int(workshop['publishedfileid'])
        if workshop['result'] != 1:  # not a WorkshopID
            continue
        gid = workshop['consumer_app_id']
        logger.info(f'Found game {gid} workshop {steam_link(wid)} {workshop["title"]}')
        yield wid, gid


def run_modman(args: argparse.Namespace, _: SnapBroker) -> None:
    '''List or download steam workshops'''
    if not args.mdir:
        args.mdir = args.exec.parent
    mparts, sparts = args.mdir.parts, Path('steamapps/workshop/content').parts
    for i in range(len(mparts) - len(sparts) + 1):
        if mparts[i:i + len(sparts)] == sparts:         # crop until suffix
            cdir = Path(*mparts[:i + len(sparts)])
            break
    else:                                               # pad with suffix
        match = 0
        for i in range(1, min(len(mparts), len(sparts)) + 1):
            if mparts[-i:] == sparts[:i]:
                match = i
        cdir = Path(*mparts[:-match if match else None]).joinpath(*sparts)
    logger.debug(f'Using {cdir}')
    if not args.ids and not args.sync and not args.copy:
        for gid, lst in find_mods(cdir, args.gid).items():
            nwid, size = len({d[0] for d in lst}), sum({d[0]: d[3] for d in lst}.values())
            rprint(f'Game {gid} found {size_format(size):>9s} {nwid} workshops and {len(lst)} mods')
            if not args.verbose:
                continue
            lst = sorted(lst, key=lambda d: d[{'TIME': 1, 'NAME': 2, 'SIZE': 3}.get(args.sort, 0)])
            for wid, mtime, name, size, path in lst:
                slink, flink = steam_link(wid), local_link(path, name)
                if mtime > tree_stat(path, path.stat().st_mtime):
                    flink = f'[dim]{flink}[/dim]'
                rprint(f'   - [{slink}] {size_format(size):>9s} {strftime(mtime)} {flink}')
        return
    try:
        wids = dict(query_gids(*query_wids(*set(args.ids))))
    except Exception as e:
        wids = dict.fromkeys(args.ids, args.gid) if args.gid else {}
        logger.error(f'Query GID for {args.ids} failed: {e}')
        if args.gid:
            logger.info(f'Using GID {args.gid} for {args.ids}')
        else:
            logger.warning(f'Skip downloading {args.ids}, please specify GID')
    if args.sync:
        wids.update({d[0]: gid for gid, lst in find_mods(cdir, args.gid).items() for d in lst})
    if wids and (cmd := steam_cmd(args.exec, args.yes)):
        logger.info(f'Using {cmd} to download {len(wids)} workshops')
        tpl, done = re.compile(r'Success[^\d]*(\d+).*\1[^\d]*(\d+)'), {}
        # SteamCMD logs maybe messy so regex is used to extract valid information
        with tempfile.NamedTemporaryFile(delete_on_close=False) as script:
            script.write('\n'.join([f'force_install_dir "{args.mdir}"', 'login anonymous'] + [
                f'workshop_download_item {gid} {wid}' for wid, gid in wids.items()
            ]).encode())
            script.close()
            for line in line_buffer(cmd, f'+runscript "{script.name}"', '+quit', check=False):
                if 'error' in line.lower():
                    logger.error(line[0 if args.verbose else 7:])
                elif args.verbose:
                    logger.debug(line)
                if 'success' not in line.lower():
                    continue
                for wid in (matched := dict((int(w), s) for (w, s) in tpl.findall(line))).keys():
                    if wid not in wids:
                        matched = {}
                if not matched and not args.verbose:
                    logger.info(line)
                for wid, size in matched.items():
                    if wid in done:
                        continue
                    size = size_format(int(done.setdefault(wid, size)))
                    logger.info(f'{len(done)}/{len(wids)} downloaded {steam_link(wid)} {size}')
    if args.copy:
        games = find_mods(cdir)
        if args.gid and args.gid not in games:
            return logger.error(f'Game ID {args.gid} not found')
        elif not args.gid and len(games) == 1:
            args.gid = list(games)[0]
        elif not args.gid:
            return logger.warning(f'Choose game ID from {list(games)}')
        mods = {path: name for _, _, name, _, path in games[args.gid] if path.is_dir()}
        olds = {m.name for m in os.scandir(args.copy) if m.is_dir()}
        logger.info(f'Syncing {len(mods)} mods for game {args.gid}')
        with poolmap(mods) as pmap:
            for dst in pmap(lambda src, dst: shutil.copytree(
                src, args.copy / dst, dirs_exist_ok=True
            ), mods.keys(), mods.values()):
                if dst.name in olds:
                    logger.info(f'[yellow]~[/] {local_link(dst, dst.name)}')
                else:
                    logger.info(f'[green]+ {local_link(dst, dst.name)}[/]')
        for mod in sorted(olds.difference(mods.values())):
            logger.warning(f'[red]- {local_link(args.copy / mod, mod)}[/]')


try:
    from packaging.version import Version
except Exception:
    @functools.total_ordering
    class Version:
        '''Simple semantic version parser like packaging.version.Version'''
        _tpl = re.compile(
            r'(?P<major>0|[1-9]\d*)\.'
            r'(?P<minor>0|[1-9]\d*)\.'
            r'(?P<patch>0|[1-9]\d*)'
            r'(?:\-(?P<pre>[\w-]+(?:\.[\w-]+)*))?'
            r'(?:\+(?P<build>[\w-]+(?:\.[\w-]+)*))?'
        )

        def __init__(self, version: str) -> None:
            m = self._tpl.search(str(version))
            if not m:
                raise ValueError(f'Invalid semantic version {version}')
            self._ver = tuple(int(i) for i in m.groups()[:3]) + m.groups()[3:]
            self._raw = m.group()

        def __str__(self) -> str: return self._raw

        def __repr__(self) -> str: return f"<Version('{self._raw}')>"

        def __hash__(self) -> int: return hash(self._ver)

        def __eq__(self, o: typing.Any) -> bool:
            if not isinstance(o, Version):
                try:
                    return self == Version(o)
                except ValueError:
                    return NotImplemented
            return self._ver[:4] == o._ver[:4]

        def __lt__(self, o: typing.Any) -> bool:
            if not isinstance(o, Version):
                try:
                    return self < Version(o)
                except ValueError:
                    return NotImplemented
            if self._ver[:3] != o._ver[:3]:
                return self._ver[:3] < o._ver[:3]
            if self._ver[3] is not None and o._ver[3] is not None:
                aparts, bparts = typing.cast(str, self._ver[3]).split('.'), o._ver[3].split('.')
                for a, b in zip(aparts, bparts, strict=False):
                    if a != b:
                        if a.isdigit() and b.isdigit():
                            return int(a) < int(b)
                        return True if a.isdigit() else (False if b.isdigit() else a < b)
                return len(aparts) < len(bparts)
            return self._ver[3] is not None and o._ver[3] is None


def asset_name(tpl: str = '{name}-{ver}-{plat}-{arch}{ext}', **k) -> str:
    '''Render asset name (e.g. foo-1.0.0-windows-amd64.exe)'''
    system, machine = platform.system().lower(), platform.machine().lower()
    if machine in ('arm', 'armv8', 'aarch64'):
        machine = 'arm64'
    if machine in ('x64', 'win64', 'x86_64', 'x86-64'):
        machine = 'amd64'
    return tpl.format(**{
        'name': PROJECT, 'ver': VERSION, 'ext': '.exe' if WINDOWS else '',
        'plat': 'macos' if system == 'darwin' else system, 'arch': machine or 'amd64', **k
    }).strip()


def run_update(args: argparse.Namespace, _: SnapBroker) -> None:
    '''Check and download updates'''
    current = abspath(sys.argv[0])  # follow symlink
    if args.gen:
        if not ONEFILE:
            for path in (BASEDIR / 'build').glob(f'{PROJECT}*{".exe" if WINDOWS else ""}'):
                if path.is_file():
                    break
            else:
                return logger.error('Could not generate version info from source file')
        else:
            path = current
        if path.parent != args.gen:
            src, path = path, Path(shutil.copy2(path, args.gen.mkdirp() / path.name))
            logger.info(f'Copied {src} => {path}')
        if '{name}' not in args.match:
            args.match = ('{name}-' + args.match).replace('--', '-')
        info = dump({'tag_name': f'v{VERSION}', 'assets': [{
            'name': asset_name(args.match),
            'size': path.stat().st_size,
            'digest': 'md5:' + hashlib.md5(path.read_bytes()).hexdigest(),
            'updated_at': strftime(path.stat().st_mtime, '%FT%XZ'),
            'browser_download_url': path.name,
        }]}, args.gen / 'latest')
        return logger.info(f'{info.read_text()}\nTest with --url={info.parent.as_uri()}')
    if args.ppid:
        logger.info(f'Welcome to v{VERSION}')
        if not args.keep:
            with suppress(psutil.NoSuchProcess, psutil.AccessDenied):
                psutil.Process(args.ppid).wait(5)
            with suppress(PermissionError):
                current.with_suffix('.old').unlink(missing_ok=True)
        if not args.args:
            return logger.warning('Nothing to do')
        argv = [str(current), *args.args]
        return os.execv(argv[0], argv) if ONEFILE else logger.debug(f'Running {argv}')
    try:
        with urllib.request.urlopen(
            f'https://api.github.com/repos/{"/".join(args.repo)}/releases/latest'
            if not args.url else urllib.parse.urljoin(args.url, 'latest'), timeout=3
        ) as rep:
            data = json.load(rep)
            assets = data['assets']
        newver = Version(data['tag_name'])
    except Exception:
        return logger.exception(f'Failed to fetch version from {args.url or args.repo}')
    if not args.force and newver <= Version(VERSION):
        return logger.info(f'Skip version v{newver}')
    logger.info(f'Found verseion v{newver} (current v{VERSION})')
    suffix = asset_name(args.match, ver=newver)
    for asset in assets:
        if asset['name'].endswith(suffix):
            break
    else:
        return logger.error('\n - '.join([
            'No candidates to download, please choose from:',
            *(asset['name'] for asset in assets)
        ]))
    logger.info(f'Found {asset["name"]} {size_format(asset["size"])} {asset["updated_at"]}')
    url = urllib.parse.urljoin(args.url or '', asset['browser_download_url'])
    target = BASEDIR / Path(asset['name']).name
    digest, colon, hval = str(asset['digest']).lower().partition(':')
    for i in range(2):
        try:
            hobj = hashlib.new(digest) if digest in hashlib.algorithms_available else None
            name = urllib.parse.urlparse(url).path
            with urllib.request.urlopen(url, timeout=10) as rep, open(target, 'wb') as f:
                pos, tot = 0, int(rep.headers.get('Content-Length', asset['size']))
                while buf := rep.read(BUFSIZE):
                    pos += f.write(buf)
                    hobj and hobj.update(buf)
                    print(f'\r\033[K[{strftime()}] {i} {name} {pos / tot:.2f}%', end='', flush=True)
                print()
            if hobj and hobj.hexdigest() != hval:
                target.unlink()
                return logger.error(f'Download failed: {digest} does not match')
            logger.info(f'Downloaded {target}')
            break
        except (KeyboardInterrupt, Exception) as e:
            print()
            target.unlink(missing_ok=True)
            if isinstance(e, TimeoutError) and url.startswith('https://github.com/'):
                url = f'https://gh-proxy.com/{url}'
                continue
            if not isinstance(e, KeyboardInterrupt):
                logger.exception('Failed to download executable')
            return
    try:
        if not WINDOWS:
            target.chmod(current.stat().st_mode if ONEFILE else 0o755)
        # this program is already compiled with python -u flag thus unbuffered
        # here we use line_buffer just to rprint log lines and check returncode
        lprint(line_buffer(target, 'test', force=False))
    except Exception:
        target.unlink()
        return logger.error('Self-test failed: skip this version')
    try:
        if not ONEFILE:                             # running from script
            return logger.warning(f'Nothing to do: tested {target}')
        with suppress(PermissionError):
            if not args.keep:
                current.unlink()
                logger.info(f'Removed {current}')
        if current.is_file():                       # keep or file locked
            backup = current.with_suffix('.old')
            backup.unlink(missing_ok=True)
            shutil.move(current, backup)
            logger.info(f'Backup {current} => {backup}')
        if Path(sys.argv[0]).is_symlink():          # link to new version
            os.unlink(sys.argv[0])
            try:
                os.symlink(target, sys.argv[0])
                logger.info(f'Update {sys.argv[0]} => {target}')
            except OSError as e:
                if e.winerror != 1314:
                    raise
                logger.warning('Failed to creat symlink on Windows')
        elif VERSION not in current.stem:           # replace executable
            logger.info(f'Rename {target} => {current}')
            target = shutil.move(target, current)
        else:
            logger.warning(f'Skipped {current} with version info')
    except Exception:
        target.unlink()
        return logger.exception('Failed to replace executable')
    argv = [str(target), *sys.argv[1:], '--ppid', str(os.getpid())]
    logger.info(f'Goodbye from v{VERSION}')
    return os.execv(argv[0], argv) if ONEFILE else logger.debug(f'Running {argv}')


def run_pack(*_) -> None:
    '''Find and rename and test artifacts'''
    dist, bsrc = (BASEDIR / 'dist').mkdirp(), BASEDIR / 'build' / PROJECT
    bdst, bzip = dist / asset_name(), dist / asset_name(ext='.zip')
    for src in bsrc.parent.iterdir():                   # filter installers
        if src.suffix.lower() in {'.msi', '.dmg', '.appimage'}:
            shutil.copy2(src, bdst.with_suffix(src.suffix))
    if (exe := bsrc.with_suffix('.exe')).is_file():     # windows onefile
        shutil.copy2(exe, bdst)
        with PZipFile(bzip, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.write(exe, exe.name)
            if (gui := bsrc.with_name(f'{PROJECT}GUI.exe')).is_file():
                zf.write(gui, gui.name)
                shutil.copy2(gui, bdst.with_name(bdst.name.replace(PROJECT, f'{PROJECT}GUI')))
    if (app := bsrc.with_suffix('.app')).is_dir():      # macOS app bundle
        macho = app / f'Contents/MacOS/{app.stem}'
        lprint(line_buffer(macho, 'test', force=False))
        if ditto := shutil.which('ditto'):
            lprint(line_buffer(ditto, '-c', '-k', '--keepParent', app, bzip))
        else:
            shutil.make_archive(str(bdst.with_suffix('')), 'zip', app.parent, app.name)
    if (elf := bsrc.with_suffix('')).is_file():         # linux onefile
        shutil.copy2(elf, bdst)
        with PZipFile(bzip, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.write(elf, elf.name)
    lprint(itertools.chain(tree_files(bsrc.parent, level=2), tree_files(bzip.parent, unpack=True)))
    if bzip.is_file():
        logger.info(f'Packed {bzip}')
    if bdst.is_file():
        logger.info(f'Copied {bdst}')
        lprint(line_buffer(bdst, 'test', force=False))


def run_test(*_) -> int:
    '''Do self-test and report errors'''
    with tempfile.TemporaryDirectory() as folder:
        base = Path(folder)
        sdir = base / 'src'
        bdir = base / 'dst'
        hdir = bdir / 'blob'
        code = sdir / 'code.py'
        text = sdir / 'text.md'
        out = base / 'export.zip'
        cfg = base / CFGFILE.name
        logger.info('TEST START'.center(20, '-'))
        try:
            brok = SnapBroker(cfg)
            assert cfg.is_file(), 'config file is not created'
            brok['knew'] = brok['ktog'] = brok['kdel'] = ''     # disable hotkey

            logger.info('set sdir'.center(20, '-'))
            with suppress(ValueError):
                brok['sdir'] = sdir
                raise AssertionError('source directory must exist')
            sdir.mkdir()
            brok['sdir'] = sdir

            logger.info('set bdir'.center(20, '-'))
            with suppress(ValueError):
                brok['bdir'] = brok.sdir / 'nested'
                raise AssertionError('nested directory is not supported')
            brok['bdir'] = bdir

            logger.info('create'.center(20, '-'))
            code.write_text('print("hello world")')
            brok['excs'] = '*.py'
            brok.create()
            brok['excs'] = ''
            text.write_text('foo')
            brok['incs'] = '*.md'
            brok.create()
            brok['incs'] = ''
            text.write_bytes(random.randbytes(4096))            # load into memory
            code.write_bytes(random.randbytes(BUFSIZE))         # with tempfile
            brok.create()
            snaps = brok.summary()
            assert len(snaps) == 3, 'no snapshot created'
            assert snaps[-1].fcnt == 0, 'files not excluded'
            assert snaps[-2].fcnt == 1, 'files not included'
            assert snaps[-3].fcnt == 2, 'files not compressed'
            assert len(list(hdir.iterdir())) == 3, 'blob files not created'

            logger.info('watchdog'.center(20, '-'))
            brok['wintv'] = 1
            brok['watch'], brok['sched'] = True, False
            brok.start = True
            logger.debug(f'Modifing {text}')
            text.write_text('bar')
            with brok._mutex:
                brok._mutex.wait(2.5)
            brok.start = False
            assert len(brok.summary()) == 4, 'new snapshot not created'

            logger.info('schedule'.center(20, '-'))
            brok['sintv'] = 1
            brok['watch'], brok['sched'] = False, True
            brok.start = True
            with brok._mutex:
                brok._mutex.wait(1.5)
            brok.start = False
            assert len(brok.summary()) == 5, 'new snapshot not created'

            logger.info('summary'.center(20, '-'))
            snaps = brok.summary()
            assert id(brok.summary()) == id(snaps), 'cache not working'

            logger.info('restore'.center(20, '-'))
            brok.restore(snaps[-2].path)
            assert text.read_text() == 'foo', 'snapshot not restored'
            assert not code.exists(), 'code file not deleted'

            logger.info('export'.center(20, '-'))
            brok.export(snaps[0].path, out.with_suffix('.tgz'))
            assert out.is_file() and out.stat().st_size, 'zip file not exported'

            logger.info('delete'.center(20, '-'))
            brok.delete_latest()
            brok.delete_oldest()
            assert len(brok.summary()) == 3, 'snapshot not deleted'

            logger.info('count'.center(20, '-'))
            brok['bcnt'] = 1
            brok.create()
            assert len(brok.summary()) == 1, 'snapshots not auto cleaned'

            logger.info('single'.center(20, '-'))
            brok['sdir'] = text
            brok.create()
            brok['sdir'] = sdir
            text.write_text('bar')
            brok.restore(brok.summary()[0].path)
            assert text.read_text() == 'foo', 'single file not restored'

            logger.info('unrefs'.center(20, '-'))
            for x in hdir.iterdir():
                x.unlink()
            os.utime(brok.summary()[0].path)                    # force cache miss
            flat = next(iter(brok.summary(check=True)[0].flat.values()))
            assert not (flat[0].exists() or flat[-1]), 'blob files missing'
        except Exception:
            logger.exception('\n'.join(tree_files(base)))
            return 1
        else:
            return 0
        finally:
            logger.info('TEST DONE'.center(20, '-'))


def run_delete(args: argparse.Namespace, brok: SnapBroker) -> str:
    rst: list[Path] = brok.delete_all() if args.all else []
    rst += [brok.delete(path) for path in args.records]
    rst += [p for p in (brok.delete_latest() for _ in range(args.latest)) if p]
    rst += [p for p in (brok.delete_oldest() for _ in range(args.oldest)) if p]
    if not rst:
        return 'No snapshots to delete'
    return ('\n - ' if len(rst) > 1 else ' ').join(['Deleted', *map(str, rst)])


def run_summary(args: argparse.Namespace, brok: SnapBroker) -> str:
    snaps = brok.summary(check=args.check)
    if not snaps:
        return f'No snapshots under {brok.bdir}'
    fwid = len(str(max((snap.fcnt for snap in snaps), default=0)))
    files, blobs, losts = set(), {}, {}
    for snap in snaps[::-1]:
        rprint(
            f'{strftime(snap.time)} {snap.type:6s} {snap.fcnt:{fwid}} files '
            f'{size_format(snap.sraw):>9s} => {size_format(snap.size):>9s} ' +
            (f'({snap.size / snap.sraw:.2%})' if snap.sraw else '')
        )
        if args.check or args.verbose:
            for rel, node in snap:
                if node[2] and not node[3]:
                    losts[node[0]] = rel
                blobs[node[0]] = node[3]
                files.add(rel)
        warn = f' [red]({len(losts)} blobs lost)[/red]' if losts and not args.verbose else ''
        if snap.name:
            rprint(f' - rename: {snap.name}')
        rprint(f' - source: {snap.sdir}\n - hashes: {snap.hdir}{warn}\n - record: {snap.path}')
        for hval, rel in itertools.islice(losts.items(), args.verbose * 10):
            rprint(f' - [red]missing {hval:016x}: {rel}[/red]')
        rprint()
        losts.clear()
    msg = f'Found {len(snaps)} snapshots of {brok.bcnt} maximum'
    if args.verbose:
        msg += f'\nTotal {len(files)} files {len(blobs)} blobs {size_format(sum(blobs.values()))}'
    return msg


def run_daemon(args: argparse.Namespace, brok: SnapBroker) -> None:
    if args.cmd != 'start':
        pidfile = PIDFile(args.pid, PIDFile.READONLY)
        if not pidfile.opened or pidfile.lock(0):
            return print('Daemon is not running')
        if not (pid := pidfile.owner) or pidfile.owned:
            return print(f'Unknown owner: {pidfile}')  # this should not happen
        if args.cmd != 'stop':
            return print(f'Daemon is running: PID {pid} {"" if args.pid else pidfile.path}')
        IPCEvent(f'{PROJECT.lower()}-{pidfile.path}').send(pid, stop=True)
        if pidfile.lock(3):         # daemon not stopped
            print(f'Daemon at {pid} stopped')
        elif pidfile.owner and not pidfile.owned:
            os.kill(pidfile.owner, signal.SIGTERM)
        else:
            print(f'Daemon stop failed: {pidfile}')
        return
    if not any(brok.srvs.values()):
        return print(f'Broker has nothing to do: check {args.config}')
    if hasattr(os, 'fork'):
        if os.fork() > 0:           # first fork, exit parent
            os._exit(0)
        os.setsid()                 # become a new session leader
        if os.fork() > 0:           # second fork, exit child
            os._exit(0)             # adopted by init process
        os.umask(0)
        os.chdir('/')
    elif not WINDOWS:
        return print('Daemonize is not supported')
    elif args.ppid is None:
        if ONEFILE:
            cmd = [sys.executable if getattr(sys, 'frozen', False) else abspath(sys.argv[0])]
        else:
            cmd = [sys.executable, abspath(__file__)]
        argv = sys.argv[1:] + ['--ppid', str(os.getpid())]
        proc = exec_command(
            *cmd, *argv,
            close_fds=True,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            startupinfo=subprocess.STARTUPINFO(
                dwFlags=subprocess.STARTF_USESHOWWINDOW,
                wShowWindow=subprocess.SW_HIDE
            ),
            creationflags=(
                subprocess.DETACHED_PROCESS |
                subprocess.CREATE_NO_WINDOW |
                subprocess.CREATE_NEW_PROCESS_GROUP
            ),
        )
        IPCEvent(name=f'{PROJECT.lower()}-daemon').wait(tout=1)  # wait for daemon start
        with suppress(psutil.NoSuchProcess, psutil.AccessDenied):
            if not (cs := psutil.Process(proc.pid).children(recursive=True)):
                pid = proc.pid
            else:
                cs.sort(key=lambda p: p.create_time(), reverse=True)
                for c in cs:
                    if c.cmdline()[-len(argv):] == argv:
                        pid = c.pid
                        break
                else:
                    return print(f'No process found with cmdline {argv}')
        return print(f'Daemon is running: PID {pid}')
    with redirect(args.log), PIDFile(args.pid) as pidfile:
        if os.path.isdir(cwd := os.environ.get('SYSTEMROOT', os.environ.get('HOME', ''))):
            with suppress(OSError):
                os.chdir(cwd)
        IPCEvent(f'{PROJECT.lower()}-daemon').send(args.ppid)
        IPCEvent(f'{PROJECT.lower()}-{pidfile.path}').wait()


def run_gui(_: argparse.Namespace, brok: SnapBroker) -> None:
    try:
        SnapGUI(brok).mainloop()
    except Exception as e:
        console(True)
        raise e


class ArgumentParser(argparse.ArgumentParser):
    '''Add support for option groups, argparse.REMAINDER and arguments for formatter class.'''
    def __init__(self, *a, **k) -> None:
        if rich_argparse:
            k.setdefault('formatter_class', rich_argparse.RichHelpFormatter)
        self._parents = k.get('parents', [])
        self._fkwargs = {
            key: k.pop(key) for key in {'indent_increment', 'max_help_position', 'width'} & set(k)
        }
        super().__init__(*a, **k)

    def _get_formatter(self): return self.formatter_class(prog=self.prog, **self._fkwargs)

    def __iter__(self) -> typing.Iterator[argparse.Action]: yield from self.walk(self)

    @classmethod
    def walk(cls, parser: argparse.ArgumentParser) -> typing.Iterator[argparse.Action]:
        for action in parser._actions:
            if action.nargs == argparse.PARSER:
                for subparser in (typing.cast(dict, action.choices) or {}).values():
                    yield from cls.walk(subparser) if subparser else []
            else:
                yield action

    def add_subparser(self, name: str, **k) -> typing.Self:
        if not hasattr(self, '_spaction'):
            self._spaction = self.add_subparsers(title='Commands', metavar='')
        k.update(self._fkwargs)
        k.setdefault('parents', self._parents)
        k.setdefault('add_help', not any([
            isinstance(a, argparse._HelpAction) for p in k['parents'] for a in self.walk(p)
        ]))
        k.setdefault('description', k.get('help'))
        sp = self._spaction.add_parser(name, **k)
        with suppress(AttributeError):
            sp._optionals.title = f'{name.title()} Options'
            sp._positionals.title = (sp._positionals.title or '').title()
        return sp

    def parse_args(self, *a, **k) -> argparse.Namespace:
        args, argv = self.parse_known_args(*a, **k)
        dest = next((a.dest for a in self if a.nargs == argparse.REMAINDER), '')
        if argv and dest in args:
            setattr(args, dest, getattr(args, dest) + argv)
        elif argv:
            self.error(gettext.gettext('unrecognized arguments: %s') % ' '.join(argv))
        return args

    def print_help(self, *a, **k) -> None:
        console(True)
        super().print_help(*a, **k)

    def error(self, *a, **k):
        console(True)
        super().error(*a, **k)


def make_parser() -> ArgumentParser:
    def urlparse(s: str) -> str:
        url = urllib.parse.urlparse(s)
        if not url.scheme or not any([url.netloc, url.path]):
            raise argparse.ArgumentTypeError(f'{s} is not a valid URL')
        return url.geturl() + '/'

    def filepath(s: str) -> Path:
        path = abspath(s)
        if not path.is_file():
            raise argparse.ArgumentTypeError(f'{s} is not a file')
        return path

    def parameter(s: str) -> tuple[str, typing.Any]:
        key, _, val = s.partition('=')
        if not key.strip():
            raise argparse.ArgumentTypeError(f'{s} is not a parameter')
        with suppress(json.JSONDecodeError):
            val = json.loads(val.strip() or 'true')
        return key.strip().lower(), val.strip() if isinstance(val, str) else val

    class Preset(argparse.Action):
        def __call__(self, parser, namespace, values, option_string=None):
            try:
                setattr(namespace, self.dest, (filepath(values[0]), values[1]))
            except argparse.ArgumentTypeError as e:
                raise argparse.ArgumentError(self, str(e)) from None

    vstr = ' '.join(APPINFO[1:])
    if ONEFILE and (gui := isgui()) is not None:
        vstr += f' (Windows {"CG"[gui]}UI subsystem)'

    gopt = argparse.ArgumentParser(add_help=False)
    g = gopt.add_argument_group('Global Options')
    g.add_argument('-h', '--help', action='help', help='show this help and exit')
    g.add_argument('-V', '--version', action='version', version=vstr, help='show version and exit')
    g.add_argument('-v', '--verbose', action='count', default=0, help='increase log verbosity')
    g.add_argument('-m', '--console', metavar='MODE', choices=('show', 'hide', 'auto'),
                   help='console mode: [i]show|hide|auto[/] (default: [i]auto[/])')
    g.add_argument('-s', '--serial', action='store_true', help='disable concurrent execution')

    bopt = argparse.ArgumentParser(add_help=False)
    g = bopt.add_argument_group('Broker Options')
    g.add_argument('-c', '--config', metavar='PATH', type=abspath, default=CFGFILE,
                   help=f'use config file (default: [i] {relpath(CFGFILE)}[/])')
    g.add_argument('-P', '--preset', metavar=('FILE', 'GAME'), nargs=2, action=Preset,
                   help='load [i]GAME[/] preset from [i]FILE[/]')
    g.add_argument('-D', '--define', metavar='KEY[=VAL]', type=parameter, action='append',
                   help='override config without saving')

    parser = ArgumentParser(
        prog=PROJECT, parents=[gopt, bopt], description=DESCSTR, add_help=False,
        epilog='See [cyan]<command> -h[/] for more helps', max_help_position=26
    )
    parser.set_defaults(task=run_gui, func=None)

    s = parser.add_subparser('gui', help='run graphical user interface (default)')
    s.set_defaults(task=run_gui)

    s = parser.add_subparser('tui', help='run terminal user interface')
    s.add_argument('--css', type=filepath, nargs='+', help='load .tcss for debugging')
    s.set_defaults(task=lambda a, b: SnapTUI(css=a.css, brok=b).run())

    s = parser.add_subparser('daemon', help='control background process')
    s.add_argument('--log', metavar='PATH', type=abspath, help='redirect stdout to log file')
    s.add_argument('--pid', metavar='PATH', type=abspath, help='enforce single via pid file')
    s.add_argument('--ppid', type=int, help=argparse.SUPPRESS)
    s.add_argument('cmd', metavar='CMD', nargs='?', choices=('start', 'status', 'stop'),
                   help='[i]start|status|stop[/] (default: [i]status[/])')
    s.set_defaults(task=run_daemon)

    s = parser.add_subparser('create', help='create a manual snapshot')
    s.set_defaults(func=lambda a, b: f'Created {b.create()}')

    s = parser.add_subparser('restore', help='recover a snapshot to [i]SDIR[/]')
    s.add_argument('record', type=filepath, help='path to the snapshot')
    s.add_argument('member', nargs='*', help='filter files by relative path')
    s.add_argument('--sdir', type=abspath, help='source directory (default: [i]SDIR[/] of record)')
    s.set_defaults(func=lambda a, b: f'Restored {b.restore(a.record, *a.member, sdir=a.sdir)}')

    s = parser.add_subparser('export', help='export a snapshot to zip file')
    s.add_argument('record', type=filepath, help='path to the snapshot')
    s.add_argument('output', type=abspath, help='path to the zip file')
    s.set_defaults(func=lambda a, b: f'Exported {b.export(a.record, a.output)}')

    s = parser.add_subparser('delete', help='delete snapshots and unused blob files')
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument('records', metavar='PATH', nargs='*', default=[], type=filepath,
                   help='remove specified snapshots')
    g.add_argument('--latest', metavar='N', nargs='?', const=1, default=0, type=int,
                   help='remove latest snapshots (default: [i]%(const)s[/])')
    g.add_argument('--oldest', metavar='N', nargs='?', const=1, default=0, type=int,
                   help='remove oldest snapshots (default: [i]%(const)s[/])')
    g.add_argument('--all', action='store_true', help='remove all snapshots')
    s.set_defaults(func=run_delete)

    s = parser.add_subparser('summary', help='list snapshots under backup directory')
    s.add_argument('--check', action='store_true', help='validate blob files')
    s.set_defaults(func=run_summary)

    cmdext = inspect.signature(steam_cmd).parameters['ext'].default
    steamcmd = shutil.which(f'steamcmd{cmdext}') or shutil.which('steamcmd')
    steamcmd = abspath(steamcmd or f'~/.steamcmd/steamcmd{cmdext}')
    s = parser.add_subparser('modman', help=run_modman.__doc__, parents=[gopt])
    s.add_argument('ids', metavar='ID', nargs='*', type=int,
                   help='collection or workshop IDs to download / update')
    s.add_argument('--exec', metavar='PATH', type=filepath, default=steamcmd,
                   help='path to SteamCMD exec (default: %(default)s)')
    s.add_argument('--mdir', type=abspath,
                   help=f'path to download mods (default: [i]{steamcmd.parent}[/])')
    s.add_argument('--copy', metavar='PATH', type=abspath,
                   help='search [i]GID[/] mods under [i]MDIR[/] and copy to here')
    s.add_argument('--sync', action='store_true', help='update all mods under [i]MDIR[/]')
    s.add_argument('--sort', metavar='ATTR', choices=['ID', 'TIME', 'NAME', 'SIZE'], default='ID',
                   help='sort mods by [[i]%(choices)s[/]] (default: %(default)s)')
    s.add_argument('--gid', type=int, help='specify Steam Game ID')
    s.add_argument('--yes', action='store_true', help='install SteamCMD if not found')
    s.set_defaults(func=run_modman)

    s = parser.add_subparser('update', help=run_update.__doc__, parents=[gopt])
    g = s.add_mutually_exclusive_group()
    g.add_argument('--gen', metavar='DIR', type=abspath, help='generate version info')
    g.add_argument('--url', type=urlparse, help='fetch latest version from URL')
    g.add_argument('--repo', metavar=('USER', 'REPO'), nargs=2, default=REPOURL.split('/')[-2:],
                   help='fetch latest release from github (default: %(default)s)')
    g.add_argument('--ppid', metavar='PID', type=int, help=argparse.SUPPRESS)
    s.add_argument('--keep', action='store_true', help='do not clean up old versions')
    s.add_argument('--force', action='store_true', help='force update to legacy versions')
    s.add_argument('--match', metavar='TPL',
                   default=inspect.signature(asset_name).parameters['tpl'].default,
                   help='asset template [[i]name, plat, arch, ver, ext[/]] (default %(default)s)')
    s.add_argument('args', nargs=argparse.REMAINDER, help=argparse.SUPPRESS)
    s.set_defaults(func=run_update)

    s = parser.add_subparser('test', help=run_test.__doc__, parents=[gopt])
    s.set_defaults(task=run_test)
    return parser


def main() -> int | None:
    try:
        args = make_parser().parse_args()
        if WINDOWS:
            signal.signal(signal.SIGBREAK, signal.default_int_handler)
        console({'show': True, 'hide': False}.get(
            args.console, args.func or args.task is not run_gui
        ), ' '.join(APPINFO[:0 if args.func else 2]))
        if args.func in {run_modman, run_update} or args.task is run_test:
            args.config = None
        elif not args.config.is_file() and args.config != CFGFILE:
            logger.warning(f'{args.config} does not exist: fallback to {CFGFILE}')
            args.config = CFGFILE
        if args.serial:
            global POOLMAP
            POOLMAP = False
        brok = SnapBroker(args.config, verbose=args.verbose, srv=not args.func)
        if args.preset:
            logger.info(brok.preset(args.preset[0], args.preset[1])['result'])
        if args.define:
            brok.update(dict(args.define))
        if not args.func:
            return args.task(args, brok)
        ts = time.perf_counter()
        if ret := (args.func(args, brok) or '').strip():
            rprint(f'{ret}\n(used time: {time.perf_counter() - ts:.3f}s)')
    except KeyboardInterrupt:
        return 130  # 128 + SIGINT
    except Exception:
        logger.exception('')
        return 1


__all__ = [
    # classes
    'Path', 'PIDFile', 'IPCEvent', 'PZipFile', 'SnapTUI', 'SnapGUI',
    'SnapConfig', 'SnapRecord', 'SnapEngine', 'SnapRouter', 'SnapBroker',
    # contants
    'ONEFILE', 'BASEDIR', 'DATADIR', 'CFGFILE', 'POOLMAP', 'APPINFO',
    # functions
    'abspath', 'getlogger', 'main',
    'load', 'dump', 'tailf', 'pidof', 'where', 'isgui', 'console',
    'browse', 'capture', 'poolmap', 'redirect', 'strftime', 'awareness',
    'play_sound', 'size_format', 'tree_stat', 'tree_files',
    'exec_result', 'exec_command', 'line_buffer', 'walk_filter',
]


def __dir__() -> list[str]: return __all__ + [i for i in globals() if i.startswith('__')]


if __name__ == '__main__':
    sys.exit(main())
