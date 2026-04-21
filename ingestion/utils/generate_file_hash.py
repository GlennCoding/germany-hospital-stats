import hashlib
from pathlib import Path


def generate_file_hash(file: Path) -> str:
    return hashlib.sha256(file.read_bytes()).hexdigest()