import hashlib
import mimetypes
import os
import sys
import tempfile
from datetime import datetime, timezone

CHUNK_SIZE = 4096

# First bytes of common file types: (signature, description, expected extensions)
SIGNATURES = [
    (b"%PDF", "PDF document", {".pdf"}),
    (b"PK\x03\x04", "ZIP-based archive or Office file", {".zip", ".docx", ".xlsx", ".pptx", ".jar", ".apk"}),
    (b"\x89PNG\r\n\x1a\n", "PNG image", {".png"}),
    (b"\xff\xd8\xff", "JPEG image", {".jpg", ".jpeg"}),
    (b"GIF8", "GIF image", {".gif"}),
    (b"MZ", "Windows executable (PE)", {".exe", ".dll", ".sys"}),
    (b"\x7fELF", "Linux executable (ELF)", {"", ".so", ".elf", ".bin"}),
]


def calculate_sha256(path):
    sha256 = hashlib.sha256()
    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(CHUNK_SIZE), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def format_time(timestamp):
    """Format a timestamp in UTC so reports are comparable across systems."""
    return datetime.fromtimestamp(timestamp, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def format_size(size):
    for unit in ("bytes", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size} bytes" if unit == "bytes" else f"{size:.1f} {unit}"
        size /= 1024


def detect_signature(path):
    """Return (description, expected_extensions) from the file's first bytes, or (None, None)."""
    with open(path, "rb") as file:
        header = file.read(8)
    for magic, description, extensions in SIGNATURES:
        if header.startswith(magic):
            return description, extensions
    return None, None


def inspect_file(path):
    stat = os.stat(path)
    extension = os.path.splitext(path)[1].lower()
    guessed_type, _ = mimet
