import hashlib
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import List, Tuple

ROOT = Path(__file__).resolve().parent.parent
RULE_SECTIONS = ("core", "cpp")


def run_git(args: List[str], cwd: Path) -> Tuple[int, str]:
    try:
        proc = subprocess.run(["git"] + args, cwd=str(cwd), stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, universal_newlines=True)
    except OSError as exc:
        return 1, str(exc)
    return proc.returncode, proc.stdout.strip()


def head_commit(root: Path) -> str:
    code, out = run_git(["rev-parse", "HEAD"], root)
    return out if code == 0 and out else "unknown"


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def to_lf(data: bytes) -> bytes:
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return data
    return text.replace("\r\n", "\n").encode("utf-8")


def atomic_write(path: Path, data: bytes, prefix: str, keep_mode: bool = False) -> None:
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=prefix, suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        if keep_mode and path.exists():
            shutil.copymode(str(path), tmp)
        os.replace(tmp, str(path))
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def newline_of(data: bytes) -> str:
    pos = data.find(b"\n")
    return "\r\n" if pos > 0 and data[pos - 1:pos] == b"\r" else "\n"


def write_bytes(path: Path, data: bytes) -> None:
    atomic_write(path.resolve(), data, ".gda-", keep_mode=True)


def write_text(path: Path, text: str) -> None:
    write_bytes(path, text.encode("utf-8"))


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key: " + key)
        result[key] = value
    return result
