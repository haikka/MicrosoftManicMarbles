"""Read an original-execution JSON trace or its lossless gzip archive.

Callers hash these uncompressed bytes, preserving existing fixture provenance.
Raw files take precedence when deliberately regenerated for new research.
"""
from pathlib import Path
import gzip


def trace_exists(path):
    path = Path(path)
    return path.is_file() or Path(str(path) + '.gz').is_file()


def trace_bytes(path):
    path = Path(path)
    if path.is_file():
        return path.read_bytes()
    with gzip.open(str(path) + '.gz', 'rb') as stream:
        return stream.read()
