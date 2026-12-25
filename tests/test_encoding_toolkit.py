import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from encoding_toolkit import decode_text, detect, encode_text, main  # noqa: E402


def test_round_trip_all_formats():
    for fmt in ("base64", "base64url", "hex", "url"):
        for text in ("hello world", "سلام عليكم", "a+b=c&d=e"):
            assert decode_text(encode_text(text, fmt), fmt) == text


def test_known_values():
    assert encode_text("hello", "base64") == "aGVsbG8="
    assert encode_text("hello", "hex") == "68656c6c6f"
    assert decode_text("aGVsbG8", "base64") == "hello"  # padding optional
    assert decode_text("0x68656c6c6f", "hex") == "hello"
    assert decode_text("68:65:6c:6c:6f", "hex") == "hello"
    assert decode_text("hello%20world", "url") == "hello world"


def test_detect_hex_beats_base64():
    result = detect("68656c6c6f20776f726c64")
    assert result[0]["format"] == "hex"
    assert result[0]["decoded"] == "hello world"


def test_detect_base64_and_url_and_unknown():
    assert detect("aGVsbG8gd29ybGQ=")[0]["format"] == "base64"
    assert detect("hello%20world")[0]["format"] == "url"
    assert detect("!!! not encoded !!!")[0]["format"] == "unknown"


def test_cli(capsys):
    assert main(["encode", "base64", "hello"]) == 0
    assert capsys.readouterr().out.strip() == "aGVsbG8="
    assert main(["decode", "hex", "zzzz"]) == 1
