import hashlib

def generate_file_hash(self) -> str:
    return hashlib.sha256(self.file.read_bytes()).hexdigest()