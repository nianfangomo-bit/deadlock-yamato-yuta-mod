import os
import sys
import struct
import zlib
from collections import defaultdict


def pack_vpk_single(src_dir, out_vpk_path):
    """Pack a directory of compiled Source 2 assets into a single VPK v2 archive (pakXX_dir.vpk)."""
    # Structure: ext -> path -> [(name, data, crc)]
    tree = defaultdict(lambda: defaultdict(list))
    total_files = 0

    for root, _, files in os.walk(src_dir):
        for fn in sorted(files):
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, src_dir).replace("\\", "/")
            if "/" in rel:
                dirpath, basename = rel.rsplit("/", 1)
            else:
                dirpath, basename = " ", rel
            if "." in basename:
                name, ext = basename.rsplit(".", 1)
            else:
                name, ext = basename, " "
            data = open(full, "rb").read()
            crc = zlib.crc32(data) & 0xFFFFFFFF
            tree[ext][dirpath].append((name, data, crc))
            total_files += 1

    # Build directory tree bytes & data blob (all stored inline in archive_index=0x7FFF)
    tree_buf = bytearray()
    data_buf = bytearray()

    for ext in sorted(tree.keys()):
        tree_buf += ext.encode("utf-8") + b"\x00"
        for dirpath in sorted(tree[ext].keys()):
            tree_buf += dirpath.encode("utf-8") + b"\x00"
            for name, data, crc in tree[ext][dirpath]:
                tree_buf += name.encode("utf-8") + b"\x00"
                entry_offset = len(data_buf)
                entry_len = len(data)
                data_buf += data
                # crc, preload_bytes=0, archive_index=0x7FFF (same file), offset, length, terminator=0xFFFF
                tree_buf += struct.pack("<IHHIIH", crc, 0, 0x7FFF, entry_offset, entry_len, 0xFFFF)
            tree_buf += b"\x00"
        tree_buf += b"\x00"
    tree_buf += b"\x00"

    # VPK v2 header (28 bytes)
    # sig=0x55AA1234, ver=2, tree_size, file_data_section_size, archive_md5_size=0, other_md5_size=0, sig_size=0
    header = struct.pack(
        "<IIIIIII",
        0x55AA1234,
        2,
        len(tree_buf),
        len(data_buf),
        0,
        0,
        0,
    )

    os.makedirs(os.path.dirname(os.path.abspath(out_vpk_path)), exist_ok=True)
    with open(out_vpk_path, "wb") as f:
        f.write(header)
        f.write(tree_buf)
        f.write(data_buf)

    print(f"Packed {total_files} files -> {out_vpk_path} ({os.path.getsize(out_vpk_path):,} bytes)")


if __name__ == "__main__":
    pack_vpk_single(sys.argv[1], sys.argv[2])
