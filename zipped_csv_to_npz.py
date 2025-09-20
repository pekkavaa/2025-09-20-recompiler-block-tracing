#!/usr/bin/env python3
# ./zipped_csv_to_npz.py traces/zipped_csv/sm64_castle_idle.zip
import sys
import zipfile
import numpy as np

def hex_to_uint(s):
    """Convert a hex string (bytes or str) to an unsigned 64-bit int."""
    if isinstance(s, bytes):
        s = s.decode()
    return int(s, 16)

def main():
    if len(sys.argv) != 2:
        raise SystemExit(f"Usage: {sys.argv[0]} <zipfile>")

    zip_path = sys.argv[1]

    with zipfile.ZipFile(zip_path, "r") as z:
        # Find the sole .txt file
        txt_files = [info for info in z.infolist()
                     if not info.is_dir() and info.filename.endswith(".txt")]
        if len(txt_files) != 1:
            raise ValueError(f"Expected exactly one .txt file, found {len(txt_files)}")

        txt_name = txt_files[0].filename
        with z.open(txt_name) as f:
            # dtype for the five columns
            dtype = np.dtype([("frame",     np.uint64),
                              ("vaddr",     np.uint64),
                              ("address",   np.uint32),
                              ("tag",       np.uint32),
                              ("blocksize", np.uint32)])

            # columns 1 (vaddr), 2 (address), 3 (tag) contain hex strings
            converters = {1: hex_to_uint, 2: hex_to_uint, 3: hex_to_uint}

            data = np.genfromtxt(f,
                                 delimiter=",",
                                 dtype=dtype,
                                 names=["frame", "vaddr", "address", "tag", "blocksize"],
                                 converters=converters,
                                 missing_values="",
                                 invalid_raise=True)

    out_path = txt_name.rsplit(".", 1)[0] + ".npz"
    np.savez_compressed(out_path, data=data)
    print(f"Saved compressed archive {out_path} ({len(data)} rows)")

if __name__ == "__main__":
    main()