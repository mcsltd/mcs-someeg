"""Low-level ctypes wrapper around the vendor DLLs.

This module is importable on non-Windows platforms; native calls will raise
:class:`UnsupportedPlatformError` when invoked.
"""

from __future__ import annotations

import ctypes
import os
import shutil
import sys
import tempfile
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, List, Optional, Sequence, Tuple

__all__ = [
    "ConversionError",
    "ConversionResult",
    "DllNotFoundError",
    "SigmanConverter",
    "Sms2BdfError",
    "UnsupportedPlatformError",
    "convert_sms_to_bdf",
    "default_dll_dir",
]

_LOCK = threading.RLock()


# ---------------------------------------------------------------------------
# Exceptions.
# ---------------------------------------------------------------------------


class Sms2BdfError(Exception):
    """Base error for sms2bdf."""


class UnsupportedPlatformError(Sms2BdfError, RuntimeError):
    """Raised when the native DLLs cannot be used on this platform."""


class DllNotFoundError(Sms2BdfError, FileNotFoundError):
    """Raised when required vendor DLLs are missing."""


class ConversionError(Sms2BdfError, RuntimeError):
    """Raised when the native conversion fails."""


# ---------------------------------------------------------------------------
# Result.
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ConversionResult:
    """Details about a completed conversion."""

    input: Path
    output: Path
    sm_path: Optional[Path]
    size_bytes: int
    total_seconds: float
    sm_seconds: Optional[float]
    bdf_seconds: float


# ---------------------------------------------------------------------------
# Mangled C++ export names (MSVC x64 ABI).
# ---------------------------------------------------------------------------

LOADER_CTOR = (
    "??0Loader@sigman@@QEAA@AEBV?$basic_string@_SU?$char_traits@_S@std@@"
    "V?$allocator@_S@2@@std@@@Z"
)
LOADER_CONTROLLER = (
    "?controller@Loader@sigman@@QEBA?AU?$pair@VController@sigman@@_N@std@@"
    "AEBV?$basic_string@_SU?$char_traits@_S@std@@V?$allocator@_S@2@@4@I@Z"
)
LOADER_EXPORT = (
    "?Export@Loader@sigman@@QEBAXAEBVController@2@AEBVConnectionInfo@2@I@Z"
)
CONVERT_TO_BDF = (
    "?convertToBDF@sigman@@YAXAEAVSMTransformer@1@AEBVConnectionInfo@1@1"
    "P6AXM@ZAEBV?$basic_string@DU?$char_traits@D@std@@V?$allocator@D@2@@std@@@Z"
)

_STRING_SSO_BYTES = 16

REQUIRED_DLLS = [
    "Loader.dll",
    "Converter.dll",
    "SMSLoader.dll",
    "SMLoader.dll",
    "SMIOLib.dll",
    "DataModel.dll",
    "Controller.dll",
    "LocalController.dll",
    "MCSUtils.dll",
    "Logger.dll",
    "Transport.dll",
]


def default_dll_dir() -> Path:
    """Directory containing the vendored DLLs shipped with the package."""
    return Path(__file__).resolve().parent / "dlls"


def _is_windows() -> bool:
    return sys.platform == "win32"


# ---------------------------------------------------------------------------
# Native type helpers (only meaningful on Windows, but definable anywhere).
# ---------------------------------------------------------------------------

if _is_windows():
    import ctypes.wintypes

    _WINTYPES = ctypes.wintypes
else:
    _WINTYPES = None  # type: ignore[assignment]


class MsvcString(ctypes.Structure):
    """Byte layout of MSVC ``std::string`` (x64)."""

    _fields_ = [
        ("_buf", ctypes.c_ubyte * _STRING_SSO_BYTES),
        ("_size", ctypes.c_size_t),
        ("_capacity", ctypes.c_size_t),
    ]


class MsvcU16String(ctypes.Structure):
    """Byte layout of MSVC ``std::u16string`` (x64)."""

    _fields_ = [
        ("_buf", ctypes.c_ubyte * _STRING_SSO_BYTES),
        ("_size", ctypes.c_size_t),
        ("_capacity", ctypes.c_size_t),
    ]


class ConnectionInfo(ctypes.Structure):
    """``sigman::ConnectionInfo`` (see networking.h)."""

    _fields_ = [
        ("host", MsvcU16String),
        ("service", MsvcU16String),
        ("protocol", ctypes.c_uint8),
        ("encoding_method", ctypes.c_int32),
    ]


assert ctypes.sizeof(MsvcString) == 32
assert ctypes.sizeof(MsvcU16String) == 32
assert ctypes.sizeof(ConnectionInfo) == 72


def _wintype(name: str, fallback):
    if _WINTYPES is not None and hasattr(_WINTYPES, name):
        return getattr(_WINTYPES, name)
    return fallback


def _make_callbacks():
    """Create WINFUNCTYPE prototypes. Must only be called on Windows."""
    if not _is_windows():
        raise UnsupportedPlatformError(
            "sms2bdf requires Windows (ctypes.WinDLL and MSVC ABI)."
        )
    process = ctypes.WINFUNCTYPE(
        None, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p
    )
    quantizer = ctypes.WINFUNCTYPE(ctypes.c_float, ctypes.c_void_p, ctypes.c_uint16)
    progress = ctypes.WINFUNCTYPE(None, ctypes.c_float)
    return process, quantizer, progress


# Lazily initialized on Windows.
PROCESS_CB = QUANTIZER_CB = PROGRESS_CB = None
if _is_windows():
    PROCESS_CB, QUANTIZER_CB, PROGRESS_CB = _make_callbacks()


# ---------------------------------------------------------------------------
# Helpers for building C++ objects.
# ---------------------------------------------------------------------------


def _make_msvc_string(text: str) -> Tuple[MsvcString, List[ctypes.Array]]:
    raw = text.encode("utf-8")
    value = MsvcString()
    value._size = len(raw)
    keepalive: List[ctypes.Array] = []

    if len(raw) < 16:
        value._capacity = 15
        if raw:
            ctypes.memmove(ctypes.addressof(value), raw, len(raw))
    else:
        value._capacity = len(raw)
        buffer = ctypes.create_string_buffer(raw)
        pointer = ctypes.c_void_p(ctypes.addressof(buffer))
        ctypes.memmove(ctypes.addressof(value), ctypes.byref(pointer), 8)
        keepalive.append(buffer)

    return value, keepalive


def _make_msvc_u16(text: str) -> Tuple[MsvcU16String, List[ctypes.Array]]:
    raw = text.encode("utf-16-le")
    units = len(raw) // 2
    value = MsvcU16String()
    value._size = units
    keepalive: List[ctypes.Array] = []

    if units < 8:
        value._capacity = 7
        if raw:
            ctypes.memmove(ctypes.addressof(value), raw, len(raw))
    else:
        value._capacity = units
        buffer = ctypes.create_string_buffer(raw + b"\x00\x00")
        pointer = ctypes.c_void_p(ctypes.addressof(buffer))
        ctypes.memmove(ctypes.addressof(value), ctypes.byref(pointer), 8)
        keepalive.append(buffer)

    return value, keepalive


def _make_connection_info(path: str) -> Tuple[ConnectionInfo, List[ctypes.Array]]:
    info = ConnectionInfo()
    host, host_keep = _make_msvc_u16(path)
    service, service_keep = _make_msvc_u16("")
    info.host = host
    info.service = service
    info.protocol = 0  # file
    info.encoding_method = 0  # no_encoding
    return info, host_keep + service_keep


# ---------------------------------------------------------------------------
# C++ exception logger (captures message, never writes to stdio).
# ---------------------------------------------------------------------------

_VEH_CB = None
if _is_windows():
    _VEH_CB = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p)

_MEM_COMMIT = 0x1000
_PAGE_NOACCESS = 0x01
_PAGE_GUARD = 0x100


class _ExceptionRecord(ctypes.Structure):
    _fields_ = [
        ("code", _wintype("DWORD", ctypes.c_uint32)),
        ("flags", _wintype("DWORD", ctypes.c_uint32)),
        ("record", ctypes.c_void_p),
        ("address", ctypes.c_void_p),
        ("number_parameters", _wintype("DWORD", ctypes.c_uint32)),
        ("information", ctypes.c_size_t * 15),
    ]


class _ExceptionPointers(ctypes.Structure):
    _fields_ = [
        ("record", ctypes.POINTER(_ExceptionRecord)),
        ("context", ctypes.c_void_p),
    ]


class _MemoryBasicInformation(ctypes.Structure):
    _fields_ = [
        ("BaseAddress", ctypes.c_void_p),
        ("AllocationBase", ctypes.c_void_p),
        ("AllocationProtect", _wintype("DWORD", ctypes.c_uint32)),
        ("RegionSize", ctypes.c_size_t),
        ("State", _wintype("DWORD", ctypes.c_uint32)),
        ("Protect", _wintype("DWORD", ctypes.c_uint32)),
        ("Type", _wintype("DWORD", ctypes.c_uint32)),
    ]


_KERNEL32 = None


def _kernel32():
    global _KERNEL32
    if _KERNEL32 is None:
        _KERNEL32 = ctypes.WinDLL("kernel32", use_last_error=True)
        _KERNEL32.VirtualQuery.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(_MemoryBasicInformation),
            ctypes.c_size_t,
        ]
        _KERNEL32.VirtualQuery.restype = ctypes.c_size_t
    return _KERNEL32


def _is_readable(address: int, size: int) -> bool:
    if not address or size <= 0:
        return False
    info = _MemoryBasicInformation()
    if (
        _kernel32().VirtualQuery(
            ctypes.c_void_p(address), ctypes.byref(info), ctypes.sizeof(info)
        )
        == 0
    ):
        return False
    if info.State != _MEM_COMMIT:
        return False
    if info.Protect & (_PAGE_NOACCESS | _PAGE_GUARD):
        return False
    base = info.BaseAddress or 0
    return address + size <= base + info.RegionSize


def _read_bytes(address: int, size: int) -> Optional[bytes]:
    if size <= 0 or size > 4096 or not _is_readable(address, size):
        return None
    try:
        return ctypes.string_at(address, size)
    except (OSError, ValueError):
        return None


def _read_cstring(address: int, max_size: int = 512) -> Optional[bytes]:
    for size in (max_size, 256, 128, 64, 32, 16, 8):
        raw = _read_bytes(address, size)
        if raw is not None:
            return raw.split(b"\x00", 1)[0]
    return None


def _decode_exception_string(field: int, size: int) -> Optional[str]:
    raw = _read_bytes(field, size)
    if not raw:
        return None
    if len(raw) >= 2 and raw[1] == 0:
        wide = _read_bytes(field, size * 2)
        if wide:
            text = wide.decode("utf-16-le", "replace").split("\x00", 1)[0]
            if text:
                return text
    text = raw.decode("utf-8", "replace").split("\x00", 1)[0]
    return text or None


def _extract_exception_message(obj: int) -> Optional[str]:
    if not obj:
        return None
    try:
        field = ctypes.c_void_p.from_address(obj + 8).value
        size = ctypes.c_size_t.from_address(obj + 0x18).value
        capacity = ctypes.c_size_t.from_address(obj + 0x20).value
    except (OSError, ValueError):
        return None

    if field and 0 < size <= 4096 and capacity >= size:
        text = _decode_exception_string(field, size)
        if text:
            return text

    if capacity == 7 and 0 < size < 8:
        raw = _read_bytes(obj + 8, size * 2)
        if raw:
            text = raw.decode("utf-16-le", "replace").split("\x00", 1)[0]
            if text:
                return text

    if capacity == 15 and 0 < size < 16:
        raw = _read_bytes(obj + 8, size)
        if raw:
            text = raw.decode("utf-8", "replace").split("\x00", 1)[0]
            if text:
                return text

    if field:
        raw = _read_cstring(field)
        if raw:
            return raw.decode("utf-8", "replace")

    return None


class _CppExceptionLogger:
    """Capture the last uncaught MSVC C++ exception message."""

    def __init__(self) -> None:
        self.last_message: Optional[str] = None
        self._kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        self._kernel32.AddVectoredExceptionHandler.argtypes = [
            _wintype("ULONG", ctypes.c_ulong),
            _VEH_CB,
        ]
        self._kernel32.AddVectoredExceptionHandler.restype = ctypes.c_void_p
        self._kernel32.RemoveVectoredExceptionHandler.argtypes = [ctypes.c_void_p]
        self._kernel32.RemoveVectoredExceptionHandler.restype = _wintype(
            "ULONG", ctypes.c_ulong
        )
        self._handler = _VEH_CB(self._on_exception)
        self._handle = self._kernel32.AddVectoredExceptionHandler(1, self._handler)

    def _on_exception(self, pointers_ptr):
        try:
            pointers = ctypes.cast(pointers_ptr, ctypes.POINTER(_ExceptionPointers))
            record = pointers.contents.record.contents
            if record.code != 0xE06D7363:
                return 0
            params = [
                record.information[i] for i in range(record.number_parameters)
            ]
            if len(params) >= 2 and params[1]:
                message = _extract_exception_message(params[1])
                if message:
                    self.last_message = message
        except Exception:
            pass
        return 0  # EXCEPTION_CONTINUE_SEARCH

    def clear(self) -> None:
        self.last_message = None

    def close(self) -> None:
        if self._handle:
            try:
                self._kernel32.RemoveVectoredExceptionHandler(self._handle)
            except Exception:
                pass
            self._handle = None


# ---------------------------------------------------------------------------
# DLL loading.
# ---------------------------------------------------------------------------


def _ensure_runtime_files(dll_dir: Path) -> None:
    missing = [
        name for name in REQUIRED_DLLS if not (dll_dir / name).is_file()
    ]
    if missing:
        raise DllNotFoundError(
            "Required native libraries not found in "
            f"{dll_dir}: {', '.join(missing)}"
        )


def _setup_dll_search(dll_dir: Path) -> List[object]:
    cookies: List[object] = []
    add = getattr(os, "add_dll_directory", None)
    if add is not None:
        cookies.append(add(str(dll_dir)))

    # Some dependencies may still use legacy search; prepend to PATH.
    current = os.environ.get("PATH", "")
    prefix = str(dll_dir)
    if not current.lower().startswith(prefix.lower() + os.pathsep.lower()):
        os.environ["PATH"] = prefix + (os.pathsep + current if current else "")
    return cookies


# ---------------------------------------------------------------------------
# Main native wrapper.
# ---------------------------------------------------------------------------


class SigmanConverter:
    """Thin ctypes wrapper around Loader.dll and Converter.dll."""

    def __init__(self, dll_dir: Optional[os.PathLike[str] | str] = None) -> None:
        if not _is_windows():
            raise UnsupportedPlatformError(
                "sms2bdf requires Windows (ctypes.WinDLL and MSVC ABI)."
            )
        if ctypes.sizeof(ctypes.c_void_p) != 8:
            raise UnsupportedPlatformError(
                "The vendor DLLs are 64-bit; use 64-bit Python."
            )

        self.dll_dir = (
            Path(dll_dir).resolve() if dll_dir is not None else default_dll_dir()
        )
        if not self.dll_dir.is_dir():
            raise DllNotFoundError(f"DLL directory not found: {self.dll_dir}")
        _ensure_runtime_files(self.dll_dir)

        self._dll_cookies: List[object] = []
        self._exception_logger: Optional[_CppExceptionLogger] = None
        self._progress_callback = None
        self._last_callback_error: Optional[BaseException] = None

        self._lock = _LOCK
        with self._lock:
            try:
                self._exception_logger = _CppExceptionLogger()
                self._dll_cookies = _setup_dll_search(self.dll_dir)
                try:
                    self._loader_dll = ctypes.WinDLL(
                        str(self.dll_dir / "Loader.dll")
                    )
                    self._converter_dll = ctypes.WinDLL(
                        str(self.dll_dir / "Converter.dll")
                    )
                except OSError as exc:
                    raise DllNotFoundError(
                        f"Could not load native DLLs from {self.dll_dir}: {exc}"
                    ) from exc
                self._bind()
                self._build_transformer()
            except BaseException:
                self.close()
                raise

    def _bind(self) -> None:
        self._loader_ctor = getattr(self._loader_dll, LOADER_CTOR)
        self._loader_ctor.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(MsvcU16String),
        ]
        self._loader_ctor.restype = None

        self._loader_controller = getattr(self._loader_dll, LOADER_CONTROLLER)
        self._loader_controller.argtypes = [
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.POINTER(MsvcU16String),
            ctypes.c_uint32,
        ]
        self._loader_controller.restype = ctypes.c_void_p

        self._loader_export = getattr(self._loader_dll, LOADER_EXPORT)
        self._loader_export.argtypes = [
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.POINTER(ConnectionInfo),
            ctypes.c_uint32,
        ]
        self._loader_export.restype = None

        self._convert_to_bdf = getattr(self._converter_dll, CONVERT_TO_BDF)
        self._convert_to_bdf.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(ConnectionInfo),
            ctypes.POINTER(ConnectionInfo),
            PROGRESS_CB,
            ctypes.POINTER(MsvcString),
        ]
        self._convert_to_bdf.restype = None

    def _build_transformer(self) -> None:
        @PROCESS_CB
        def process(_this, _attributes, _metrics):
            return None

        @QUANTIZER_CB
        def quantizer(_this, _channel):
            return 1.0

        self._process_callback = process
        self._quantizer_callback = quantizer

        vtable = (ctypes.c_void_p * 2)()
        vtable[0] = ctypes.cast(process, ctypes.c_void_p)
        vtable[1] = ctypes.cast(quantizer, ctypes.c_void_p)

        instance = (ctypes.c_void_p * 1)()
        instance[0] = ctypes.cast(vtable, ctypes.c_void_p)

        self._transformer_vtable = vtable
        self._transformer = instance

    @staticmethod
    def _new_loader_object() -> ctypes.Array:
        return ctypes.create_string_buffer(64)

    def _make_loader(self, name: str) -> ctypes.Array:
        loader_object = self._new_loader_object()
        name_string, _ = _make_msvc_u16(name)
        self._loader_ctor(ctypes.addressof(loader_object), ctypes.byref(name_string))
        return loader_object

    def close(self) -> None:
        logger = getattr(self, "_exception_logger", None)
        if logger is not None:
            logger.close()
            self._exception_logger = None
        self._dll_cookies = []

    def _native_error(self, action: str, exc: Optional[BaseException] = None) -> ConversionError:
        message = None
        if self._exception_logger is not None:
            message = self._exception_logger.last_message
        if message:
            detail = f"{action}: {message}"
        elif exc is not None:
            detail = f"{action}: {exc}"
        else:
            detail = action
        err = ConversionError(detail)
        if exc is not None:
            err.__cause__ = exc
        return err

    def _run_native(self, action: str, fn):
        if self._exception_logger is not None:
            self._exception_logger.clear()
        try:
            return fn()
        except OSError as exc:
            winerror = getattr(exc, "winerror", None)
            if winerror == -529697949 or "0xe06d7363" in str(exc).lower():
                raise self._native_error(action, exc)
            raise ConversionError(f"{action}: {exc}") from exc
        except Exception as exc:
            raise ConversionError(f"{action}: {exc}") from exc

    def _sms_to_sm(self, source: Path, destination: Path) -> None:
        source = Path(source)
        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            destination.unlink()

        sms_loader = self._make_loader("SMSLoader")
        path_string, _path_keep = _make_msvc_u16(str(source))
        controller_pair = ctypes.create_string_buffer(64)
        self._run_native(
            "SMSLoader.controller failed",
            lambda: self._loader_controller(
                ctypes.addressof(sms_loader),
                ctypes.addressof(controller_pair),
                ctypes.byref(path_string),
                0,
            ),
        )

        sm_loader = self._make_loader("SMLoader")
        out_info, _out_keep = _make_connection_info(str(destination))
        self._run_native(
            "SMLoader.Export failed",
            lambda: self._loader_export(
                ctypes.addressof(sm_loader),
                ctypes.addressof(controller_pair),
                ctypes.byref(out_info),
                0,
            ),
        )

        if not destination.is_file() or destination.stat().st_size == 0:
            raise ConversionError(
                f"SMLoader did not produce a usable .sm file: {destination}"
            )

    def _make_progress_callback(self, progress: Optional[Callable[[float], None]]):
        self._last_callback_error = None
        last_reported = [-1.0]

        @PROGRESS_CB
        def callback(value):
            try:
                value_f = float(value)
                if progress is not None and value_f != last_reported[0]:
                    last_reported[0] = value_f
                    progress(value_f)
            except BaseException as exc:
                # Never unwind through the foreign frame. Record and let the
                # caller fail after the native call returns.
                if self._last_callback_error is None:
                    self._last_callback_error = exc
            return None

        self._progress_callback = callback
        return callback

    def _sm_to_bdf(
        self,
        source: Path,
        destination: Path,
        *,
        delimiter: str,
        progress: Optional[Callable[[float], None]] = None,
    ) -> None:
        source = Path(source)
        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            destination.unlink()

        in_info, _in_keep = _make_connection_info(str(source))
        out_info, _out_keep = _make_connection_info(str(destination))
        delimiter_string, _delimiter_keep = _make_msvc_string(delimiter)

        progress_callback = self._make_progress_callback(progress)

        self._run_native(
            "convertToBDF failed",
            lambda: self._convert_to_bdf(
                ctypes.addressof(self._transformer),
                ctypes.byref(in_info),
                ctypes.byref(out_info),
                progress_callback,
                ctypes.byref(delimiter_string),
            ),
        )

        if self._last_callback_error is not None:
            err = self._last_callback_error
            self._last_callback_error = None
            raise ConversionError(f"progress callback failed: {err}") from err

        if not destination.is_file() or destination.stat().st_size == 0:
            raise ConversionError(
                f"convertToBDF did not produce a usable file: {destination}"
            )


# ---------------------------------------------------------------------------
# Public convert function.
# ---------------------------------------------------------------------------


_CONVERTER_CACHE: dict[Path, SigmanConverter] = {}


def _resolve_output(input_path: Path, output) -> Path:
    return Path(output).resolve() if output else input_path.with_suffix(".bdf")


def convert_sms_to_bdf(
    input_path: os.PathLike[str] | str,
    output_path: os.PathLike[str] | str | None = None,
    *,
    dll_dir: os.PathLike[str] | str | None = None,
    progress: Optional[Callable[[float], None]] = None,
    keep_sm: bool = False,
    sm_path: os.PathLike[str] | str | None = None,
    delimiter: str = " ",
) -> ConversionResult:
    """Convert a ``.SMS``/``.sm`` file to BDF using the vendored DLLs.

    Args:
        input_path: Source ``.SMS`` or native ``.sm`` file.
        output_path: Destination ``.bdf``; defaults to ``<input>.bdf``.
        dll_dir: Directory with vendor DLLs; defaults to ``sms2bdf/dlls``.
        progress: Optional callback called with 0..100 percentage.
        keep_sm: Keep the intermediate ``.sm`` file.
        sm_path: Explicit path for the intermediate ``.sm`` (implies keeping).
        delimiter: Annotation separator; ``" "`` matches ConverterStandalone.

    Returns:
        :class:`ConversionResult` with paths, size and timings.

    Raises:
        DllNotFoundError: Required DLLs are missing.
        UnsupportedPlatformError: Platform is not 64-bit Windows.
        ConversionError: Native conversion failed.
    """
    if not _is_windows():
        raise UnsupportedPlatformError(
            "sms2bdf requires Windows (ctypes.WinDLL and MSVC ABI)."
        )

    source = Path(input_path).resolve()
    if not source.is_file():
        raise FileNotFoundError(f"input file not found: {source}")

    destination = _resolve_output(source, output_path)
    if source == destination:
        raise ValueError("output path must differ from input path")

    input_suffix = source.suffix.lower()
    if sm_path is not None and input_suffix == ".sm":
        raise ValueError("sm_path is only meaningful when input is .SMS")

    resolved_dll_dir = (
        Path(dll_dir).resolve() if dll_dir is not None else default_dll_dir()
    )

    temp_dir: Optional[Path] = None
    native_sm: Path
    cleanup_sm: Path | None = None

    with _LOCK:
        converter = _CONVERTER_CACHE.get(resolved_dll_dir)
        if converter is None:
            converter = SigmanConverter(resolved_dll_dir)
            _CONVERTER_CACHE[resolved_dll_dir] = converter

        total_start = time.perf_counter()
        sm_seconds: Optional[float] = None

        try:
            if input_suffix == ".sm":
                native_sm = source
            else:
                if sm_path is not None:
                    native_sm = Path(sm_path).resolve()
                elif keep_sm:
                    native_sm = destination.with_suffix(".sm")
                    if native_sm == source:
                        native_sm = destination.with_suffix(".native.sm")
                else:
                    temp_dir = Path(tempfile.mkdtemp(prefix="sms2bdf_"))
                    native_sm = temp_dir / (source.stem + ".sm")

                sm_start = time.perf_counter()
                try:
                    converter._sms_to_sm(source, native_sm)
                except BaseException:
                    if native_sm.exists():
                        native_sm.unlink(missing_ok=True)
                    raise
                sm_seconds = time.perf_counter() - sm_start

            if not (keep_sm or sm_path is not None):
                cleanup_sm = native_sm

            bdf_start = time.perf_counter()
            try:
                converter._sm_to_bdf(
                    native_sm,
                    destination,
                    delimiter=delimiter,
                    progress=progress,
                )
            except BaseException:
                if destination.exists():
                    destination.unlink(missing_ok=True)
                raise
            bdf_seconds = time.perf_counter() - bdf_start

            return ConversionResult(
                input=source,
                output=destination,
                sm_path=native_sm if (keep_sm or sm_path is not None) else None,
                size_bytes=destination.stat().st_size,
                total_seconds=time.perf_counter() - total_start,
                sm_seconds=sm_seconds,
                bdf_seconds=bdf_seconds,
            )
        finally:
            if cleanup_sm is not None and cleanup_sm.exists():
                cleanup_sm.unlink(missing_ok=True)
            if temp_dir is not None:
                shutil.rmtree(temp_dir, ignore_errors=True)
