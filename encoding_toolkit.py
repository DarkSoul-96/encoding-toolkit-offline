#!/usr/bin/env python3
"""Encode, decode and identify Base64 / Hex / URL text — fully offline.

Built with AI assistance and published under Mohamed's (Dark Soul)
supervision and review — not hand-written by him.
"""
import argparse
import base64
import binascii
import json
import re
import sys
import urllib.parse

FORMATS = ("base64", "base64url", "hex", "url")


def encode_text(text: str, fmt: str) -> str:
    raw = text.encode("utf-8")
    if fmt == "base64":
        return base64.b64encode(raw).decode("ascii")
    if fmt == "base64url":
        return base64.urlsafe_b64encode(raw).decode("ascii")
    if fmt == "hex":
        return raw.hex()
    if fmt == "url":
        return urllib.parse.quote(text, safe="")
    raise ValueError(f"unknown format: {fmt}")


def decode_text(text: str, fmt: str) -> str:
    value = text.strip()
    if fmt == "base64":
        padded = value + "=" * (-len(value) % 4)
        return base64.b64decode(padded, validate=True).decode("utf-8")
    if fmt == "base64url":
        padded = value + "=" * (-len(value) % 4)
        return base64.urlsafe_b64decode(padded).decode("utf-8")
    if fmt == "hex":
        cleaned = re.sub(r"[\s:]", "", value)
        if cleaned.lower().startswith("0x"):
            cleaned = cleaned[2:]
        return bytes.fromhex(cleaned).decode("utf-8")
    if fmt == "url":
        return urllib.parse.unquote(value)
    raise ValueError(f"unknown format: {fmt}")


def _printable_ratio(text: str) -> float:
    if not text:
        return 0.0
    good = sum(1 for ch in text if ch.isprintable() or ch in "\n\r\t")
    return good / len(text)


def detect(value: str) -> list[dict]:
    """Guess the encoding of *value*. Returns candidates, best first."""
    text = value.strip()
    candidates = []

    def add(fmt, confidence, decoded, reason_en, reason_ar):
        candidates.append({
            "format": fmt, "confidence": confidence,
            "decoded": decoded, "reason_en": reason_en, "reason_ar": reason_ar,
        })

    # Hex: only hex digits (optional 0x / spaces / colons), even length.
    hex_clean = re.sub(r"[\s:]", "", text)
    if hex_clean.lower().startswith("0x"):
        hex_clean = hex_clean[2:]
    if len(hex_clean) >= 4 and len(hex_clean) % 2 == 0 and re.fullmatch(r"[0-9a-fA-F]+", hex_clean):
        try:
            decoded = bytes.fromhex(hex_clean).decode("utf-8")
            if _printable_ratio(decoded) >= 0.9:
                add("hex", "high", decoded,
                    "only hex digits, even length, decodes to readable text",
                    "أرقام وحروف هيكس بس وطولها زوجي وبتتفك لنص مقروء")
        except (ValueError, UnicodeDecodeError):
            pass

    # URL encoding: contains %XX escapes.
    if re.search(r"%[0-9a-fA-F]{2}", text):
        decoded = urllib.parse.unquote(text)
        if decoded != text:
            add("url", "high", decoded,
                "contains %XX escape sequences",
                "فيه تسلسلات هروب %XX بتاعة الروابط")

    # Base64 / Base64URL.
    if len(text) >= 4 and re.fullmatch(r"[A-Za-z0-9+/=_-]+", text) and len(text) % 4 != 1:
        is_urlsafe = "-" in text or "_" in text
        fmt = "base64url" if is_urlsafe else "base64"
        # Pure hex strings also parse as base64; hex already ranked above.
        if not (candidates and candidates[0]["format"] == "hex"):
            try:
                decoded = decode_text(text, fmt)
                if _printable_ratio(decoded) >= 0.9 and decoded.strip():
                    add(fmt, "medium", decoded,
                        "base64 alphabet and decodes to readable text "
                        "(encoding is not encryption — anyone can decode it)",
                        "حروف Base64 وبيتفك لنص مقروء "
                        "(الترميز مش تشفير — أي حد يقدر يفكه)")
            except (ValueError, UnicodeDecodeError, binascii.Error):
                pass

    if not candidates:
        add("unknown", "low", "",
            "does not look like base64, hex or URL encoding",
            "مش شكله Base64 ولا هيكس ولا ترميز روابط")
    return candidates


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Encode/decode/identify Base64, Hex and URL text offline. "
                    "ترميز وفك وتعرّف على Base64 وهيكس وروابط — أوفلاين.")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("encode", "decode"):
        p = sub.add_parser(name)
        p.add_argument("format", choices=FORMATS)
        p.add_argument("text", nargs="?", help="text (or pipe via stdin)")
    p = sub.add_parser("detect")
    p.add_argument("text", nargs="?", help="text (or pipe via stdin)")
    p.add_argument("--lang", choices=("en", "ar"), default="en")
    p.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    text = args.text if args.text is not None else sys.stdin.read().rstrip("\n")
    try:
        if args.command == "encode":
            print(encode_text(text, args.format))
        elif args.command == "decode":
            print(decode_text(text, args.format))
        else:
            results = detect(text)
            if args.json:
                print(json.dumps(results, ensure_ascii=False, indent=2))
            else:
                for r in results:
                    reason = r["reason_ar"] if args.lang == "ar" else r["reason_en"]
                    print(f"[{r['confidence']}] {r['format']}: {reason}")
                    if r["decoded"]:
                        print(f"  -> {r['decoded']}")
    except (ValueError, UnicodeDecodeError, binascii.Error) as exc:
        print(f"error: cannot {args.command} as {getattr(args, 'format', '?')}: {exc}",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
