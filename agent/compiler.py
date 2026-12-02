"""Compile and run C++ solutions. Supports g++/clang++ and MSVC (via vcvars64.bat)."""
import os
import shutil
import subprocess
from pathlib import Path

from .config import CONFIG

SHIM_HEADER = """#pragma once
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <cctype>
#include <chrono>
#include <climits>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <functional>
#include <iomanip>
#include <iostream>
#include <iterator>
#include <limits>
#include <list>
#include <map>
#include <memory>
#include <numeric>
#include <optional>
#include <queue>
#include <random>
#include <set>
#include <sstream>
#include <stack>
#include <string>
#include <tuple>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>
"""


def _find_vcvars() -> Path | None:
    candidates = []
    vswhere = Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / \
        "Microsoft Visual Studio" / "Installer" / "vswhere.exe"
    if vswhere.exists():
        try:
            out = subprocess.run(
                [str(vswhere), "-all", "-products", "*", "-property", "installationPath"],
                capture_output=True, text=True, timeout=30,
            ).stdout.splitlines()
            candidates += [Path(p.strip()) for p in out if p.strip()]
        except Exception:
            pass
    for base in candidates:
        v = base / "VC" / "Auxiliary" / "Build" / "vcvars64.bat"
        if v.exists():
            return v
    return None


def detect_compiler() -> dict:
    """Return {'kind': 'gcc'|'msvc', ...} or raise RuntimeError."""
    for name in ("g++", "clang++"):
        path = shutil.which(name)
        if path:
            return {"kind": "gcc", "path": path}
    vc = _find_vcvars()
    if vc:
        return {"kind": "msvc", "vcvars": str(vc)}
    raise RuntimeError("No C++ compiler found (g++, clang++, or MSVC Build Tools).")


def _ensure_shim() -> Path:
    shim = CONFIG.build_dir / "shim"
    hdr = shim / "bits" / "stdc++.h"
    if not hdr.exists():
        hdr.parent.mkdir(parents=True, exist_ok=True)
        hdr.write_text(SHIM_HEADER, encoding="utf-8")
    return shim


def compile_cpp(src: Path, exe: Path) -> tuple[bool, str]:
    """Compile src -> exe. Returns (ok, compiler log)."""
    comp = detect_compiler()
    CONFIG.build_dir.mkdir(parents=True, exist_ok=True)
    exe.parent.mkdir(parents=True, exist_ok=True)
    if comp["kind"] == "gcc":
        cmd = [comp["path"], "-std=c++17", "-O2", str(src), "-o", str(exe)]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        return r.returncode == 0, (r.stdout + r.stderr).strip()

    shim = _ensure_shim()
    bat = CONFIG.build_dir / "build.bat"
    bat.write_text(
        "@echo off\r\n"
        f'call "{comp["vcvars"]}" >nul\r\n'
        "if errorlevel 1 exit /b 1\r\n"
        f'cl /nologo /std:c++17 /O2 /EHsc /utf-8 /I"{shim}" "{src}" '
        f'/Fo"{exe.with_suffix(".obj")}" /Fe"{exe}"\r\n',
        encoding="utf-8",
    )
    r = subprocess.run(["cmd", "/c", str(bat)], capture_output=True, text=True, timeout=300)
    log = (r.stdout + r.stderr).strip()
    return r.returncode == 0 and exe.exists(), log


def run_exe(exe: Path, stdin_text: str) -> tuple[str, str, str]:
    """Run exe. Returns (status, stdout, stderr); status in OK|TLE|RE."""
    try:
        r = subprocess.run(
            [str(exe)], input=stdin_text, capture_output=True, text=True,
            timeout=CONFIG.run_timeout,
        )
    except subprocess.TimeoutExpired:
        return "TLE", "", f"Time limit exceeded ({CONFIG.run_timeout}s)"
    if r.returncode != 0:
        return "RE", r.stdout, f"exit code {r.returncode}\n{r.stderr}"
    return "OK", r.stdout, r.stderr


def outputs_match(got: str, expected: str) -> bool:
    """Token-wise comparison with tolerance for floating point values."""
    g, e = got.split(), expected.split()
    if len(g) != len(e):
        return False
    for a, b in zip(g, e):
        if a == b:
            continue
        try:
            fa, fb = float(a), float(b)
        except ValueError:
            return False
        if abs(fa - fb) > 1e-6 * max(1.0, abs(fb)):
            return False
    return True
