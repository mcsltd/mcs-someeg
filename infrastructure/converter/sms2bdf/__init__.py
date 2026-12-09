"""sms2bdf - convert SomEEG/Sigma SMS recordings to BDF using vendored DLLs."""

from .core import (
    ConversionError,
    ConversionResult,
    DllNotFoundError,
    SigmanConverter,
    Sms2BdfError,
    UnsupportedPlatformError,
    convert_sms_to_bdf,
    default_dll_dir,
)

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

__version__ = "0.1.0"
