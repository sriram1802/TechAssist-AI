from pathlib import Path

def parse_log_file(file_path):
    """Read non-empty log lines from a UTF-8 text file."""
    path = Path(file_path)
    return [line.strip() for line in path.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip()]
