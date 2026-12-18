from __future__ import annotations

import argparse
import shutil
import sys
import time
from pathlib import Path
from typing import Optional, Sequence

from .core import (
    ConversionError,
    DllNotFoundError,
    SigmanConverter,
    UnsupportedPlatformError,
    convert_sms_to_bdf,
    default_dll_dir,
)


def _format_size(size: int) -> str:
    value = float(size)
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if value < 1024.0 or unit == "TiB":
            return f"{value:.0f} {unit}" if unit == "B" else f"{value:.2f} {unit}"
        value /= 1024.0
    return f"{value:.2f} TiB"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sms2bdf",
        description=(
            "Convert SomEEG/Sigma .SMS (or native .sm) to BDF using the "
            "vendored Loader/Converter DLLs through ctypes."
        ),
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("input", help="Input .SMS or .sm file")
    parser.add_argument(
        "-o",
        "--output",
        help="Output file. Defaults to <input>.bdf, or <input>.sm with --sm-only.",
    )
    parser.add_argument(
        "--sm-only",
        action="store_true",
        help="Stop after producing the native .sm file (no BDF conversion).",
    )
    parser.add_argument(
        "--keep-sm",
        action="store_true",
        help="Keep the intermediate .sm next to the output file.",
    )
    parser.add_argument(
        "--delimiter",
        default=" ",
        help=(
            "Separator inserted between event type and value in BDF "
            "annotations. A single space matches ConverterStandalone "
            "(default: '%(default)s')."
        ),
    )
    parser.add_argument(
        "--dll-dir",
        default=str(default_dll_dir()),
        help="Directory containing the vendor DLLs.",
    )
    parser.add_argument(
        "--no-progress",
        action="store_true",
        help="Disable progress output.",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    input_path = Path(args.input).resolve()
    if not input_path.is_file():
        parser.error(f"input file not found: {input_path}")

    output = Path(args.output).resolve() if args.output else None

    if args.sm_only:
        sm_target = output or input_path.with_suffix(".sm")
        if sm_target.suffix.lower() != ".sm":
            sm_target = sm_target.with_suffix(".sm")
        if input_path == sm_target:
            parser.error("output path must differ from the input path")
        try:
            converter = SigmanConverter(args.dll_dir)
        except (DllNotFoundError, UnsupportedPlatformError, OSError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2

        if input_path.suffix.lower() == ".sm":
            sm_target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(input_path, sm_target)
            print(f"Done: {sm_target}", flush=True)
            return 0

        print(f"Decoding {input_path.name} -> {sm_target.name} ...", flush=True)
        start = time.perf_counter()
        try:
            converter._sms_to_sm(input_path, sm_target)
        except ConversionError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        elapsed = time.perf_counter() - start
        print(
            f"  .sm written: {_format_size(sm_target.stat().st_size)} in {elapsed:.2f}s",
            flush=True,
        )
        print(f"Done: {sm_target}", flush=True)
        return 0

    last = [-1]

    def progress(value: float) -> None:
        rounded = int(value)
        if rounded != last[0]:
            last[0] = rounded
            sys.stderr.write(f"\r  converting: {value:6.2f}%")
            sys.stderr.flush()
            if value >= 100.0:
                sys.stderr.write("\n")
                sys.stderr.flush()

    destination = output or input_path.with_suffix(".bdf")
    is_sm = input_path.suffix.lower() == ".sm"

    if is_sm:
        print(f"Using native input: {input_path}", flush=True)
        print(f"Converting {input_path.name} -> {destination.name} ...", flush=True)
    else:
        print(f"Decoding {input_path.name} ...", flush=True)
        print(f"Converting to {destination.name} ...", flush=True)

    try:
        result = convert_sms_to_bdf(
            input_path,
            output,
            dll_dir=args.dll_dir,
            progress=None if args.no_progress else progress,
            keep_sm=args.keep_sm,
            delimiter=args.delimiter,
        )
    except (DllNotFoundError, UnsupportedPlatformError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except (ConversionError, FileNotFoundError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if result.sm_seconds is not None:
        sm_size = result.sm_path.stat().st_size if result.sm_path and result.sm_path.exists() else None
        if sm_size is not None:
            print(
                f"  .sm decoded: {_format_size(sm_size)} in {result.sm_seconds:.2f}s",
                flush=True,
            )
        else:
            print(f"  .sm decoded in {result.sm_seconds:.2f}s", flush=True)
    print(
        f"  BDF written: {_format_size(result.size_bytes)} in {result.bdf_seconds:.2f}s",
        flush=True,
    )
    print(f"Done: {result.output}  (total {result.total_seconds:.2f}s)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
