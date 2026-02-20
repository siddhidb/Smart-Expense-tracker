import os
from file_utils import calculate_file_hash


def test_calculate_file_hash(tmp_path):
    p = tmp_path / "hello.txt"
    p.write_text("hello world")
    h = calculate_file_hash(str(p))
    assert isinstance(h, str) and len(h) == 64
