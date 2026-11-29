#!/usr/bin/env python3
"""
Mushihimesama Futari 360 BGM fix - public release patcher.

Usage:
  python futari_bgm_fix.py <game folder>
  (the folder holding default.xex; no argument = ask with input())

Requires: Python 3.8+, pycryptodome (see requirements.txt).
"""
import hashlib
import json
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from xexbuild import build_xex  # noqa: E402
from xexcommon import Xex2  # noqa: E402
from xexverify import verify  # noqa: E402

PATCH_JSON = os.path.join(HERE, "futari_bgm_fix.json")


def unpack_basic(data):
    x = Xex2(data)
    ff = x.file_format()
    if ff is None:
        raise ValueError("no file format info")
    session = x.session_key()
    body = data[x.header_size:]
    if ff["encryption"] == 1:
        from xexcommon import aes_cbc_decrypt_zero_iv

        body = aes_cbc_decrypt_zero_iv(session, body[: len(body) // 16 * 16])
    elif ff["encryption"] != 0:
        raise ValueError("unsupported encryption %d" % ff["encryption"])
    if ff["compression"] == 0:
        return bytes(body), x
    if ff["compression"] != 1:
        raise ValueError("unsupported compression %d" % ff["compression"])
    out = bytearray()
    p = 0
    for dsz, zsz in ff["basic_blocks"]:
        out += body[p : p + dsz]
        out += bytes(zsz)
        p += dsz
    ps = 0x1000 if x.security()["image_flags"] & 0x10000000 else 0x10000
    total = sum(pc for pc, _, _, _ in x.page_descriptors()) * ps
    out += bytes(max(0, total - len(out)))
    return bytes(out), x


def load_patch():
    with open(PATCH_JSON, "r", encoding="utf-8") as f:
        return json.load(f)


def resolve_game_dir(arg):
    if arg:
        p = os.path.abspath(arg)
    else:
        p = input("Game folder (the folder holding default.xex): ").strip()
        if (p.startswith('"') and p.endswith('"')) or (p.startswith("'") and p.endswith("'")):
            p = p[1:-1]
        p = os.path.abspath(p)
    if os.path.isfile(p) and os.path.basename(p).lower() == "default.xex":
        p = os.path.dirname(p)
    return p


def file_path(game_dir, key):
    # key uses forward slashes in JSON
    return os.path.join(game_dir, *key.split("/"))


def read_file(path):
    with open(path, "rb") as f:
        return f.read()


def verify_built(data):
    x = Xex2(data)
    vr = verify(data[: x.header_size], data[x.header_size :])
    return vr["matched"] == vr["blocks"] and vr["last_digest_zero"]


def decide_file(key, info, game_dir):
    path = file_path(game_dir, key)
    if not os.path.exists(path):
        raise FileNotFoundError("missing file: %s" % path)
    data = read_file(path)
    try:
        img, x = unpack_basic(data)
    except Exception as e:
        msg = str(e)
        if "compression 2" in msg or "unsupported compression 2" in msg:
            raise ValueError(
                "%s: unsupported XEX format (LZX/normal compression); expected basic-compressed retail XEX" % key
            ) from e
        if "compression 3" in msg or "unsupported compression 3" in msg:
            raise ValueError("%s: unsupported XEX format (delta compression)" % key) from e
        if "unsupported encryption" in msg:
            raise ValueError("%s: unsupported XEX encryption: %s" % (key, msg)) from e
        raise ValueError("%s: failed to unpack XEX: %s" % (key, msg)) from e

    expected_size = info["image_size"]
    if len(img) != expected_size:
        return {
            "status": "MISMATCH",
            "key": key,
            "path": path,
            "reason": "image size %d != expected %d" % (len(img), expected_size),
            "first_bad_off": None,
        }

    is_patched = True
    is_clean = True
    mismatch_off = None
    for r in info["runs"]:
        off = r["off"]
        ln = r["len"]
        cur = img[off : off + ln]
        new_bytes = bytes.fromhex(r["new"])
        cur_is_new = cur == new_bytes
        cur_is_orig = hashlib.sha1(cur).hexdigest() == r["orig_sha1"]
        if not cur_is_new:
            is_patched = False
        if not cur_is_orig:
            is_clean = False
            if mismatch_off is None:
                mismatch_off = off

    if is_patched:
        status = "PATCHED"
    elif is_clean:
        status = "CLEAN"
    else:
        status = "MISMATCH"

    return {
        "status": status,
        "key": key,
        "path": path,
        "data": data,
        "img": img,
        "x": x,
        "first_bad_off": mismatch_off,
        "reason": None,
    }


def apply_patch(file_info, patch_info):
    img = bytearray(file_info["img"])
    for r in patch_info["runs"]:
        off = r["off"]
        ln = r["len"]
        new_bytes = bytes.fromhex(r["new"])
        img[off : off + ln] = new_bytes
    data = file_info["data"]
    x = file_info["x"]
    header = data[: x.header_size]
    out = build_xex(header, bytes(img))
    if not verify_built(out):
        raise RuntimeError("%s: xexverify FAILED after rebuild, aborting write" % file_info["key"])
    return out


def write_patched(path, out_bytes, original_data):
    bak = path + ".bak"
    if not os.path.exists(bak):
        # copy of original file
        with open(bak, "wb") as f:
            f.write(original_data)
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(out_bytes)
    os.replace(tmp, path)


def main(argv):
    started_without_args = len(argv) < 2
    try:
        game_dir = resolve_game_dir(argv[1] if len(argv) >= 2 else None)
        if not os.path.isdir(game_dir):
            print("Error: not a folder: %s" % game_dir)
            return 1

        patch = load_patch()
        files = patch["files"]
        # preserve JSON order (insertion order)
        keys = list(files.keys())

        # Step 1: decide all files, no writes
        decisions = []
        for key in keys:
            info = files[key]
            try:
                dec = decide_file(key, info, game_dir)
            except FileNotFoundError as e:
                print("Error: %s" % e)
                dec = {"status": "MISMATCH", "key": key, "path": file_path(game_dir, key), "first_bad_off": None, "reason": str(e)}
            except Exception as e:
                print("Error: %s" % e)
                dec = {"status": "MISMATCH", "key": key, "path": file_path(game_dir, key), "first_bad_off": None, "reason": str(e)}
            decisions.append((key, dec))

        mismatches = [(k, d) for k, d in decisions if d["status"] == "MISMATCH"]
        if mismatches:
            for k, d in mismatches:
                off = d.get("first_bad_off")
                if off is None:
                    print("MISMATCH: %s (%s)" % (k, d.get("reason", "unknown")))
                else:
                    print("MISMATCH: %s first bad run offset 0x%X" % (k, off))
            print("not a supported copy of the game, nothing changed")
            return 1

        all_patched = all(d["status"] == "PATCHED" for _, d in decisions)
        if all_patched:
            print("already patched")
            return 0

        # Build and verify every CLEAN file before writing any.
        built = {}
        for key, dec in decisions:
            if dec["status"] == "CLEAN":
                built[key] = apply_patch(dec, files[key])

        for key, dec in decisions:
            if dec["status"] == "PATCHED":
                print("%s: already patched" % key)
                continue
            write_patched(dec["path"], built[key], dec["data"])
            print("%s: patched" % key)

        print("done")
        return 0

    except Exception as e:
        print("Error: %s" % e)
        return 1
    finally:
        if started_without_args and sys.stdin.isatty() and os.environ.get("FUTARI_BGM_FIX_BAT") != "1":
            try:
                input("Press Enter to exit...")
            except Exception:
                pass


if __name__ == "__main__":
    sys.exit(main(sys.argv))
