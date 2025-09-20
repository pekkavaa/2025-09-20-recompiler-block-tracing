import numpy as np
import argparse
from pathlib import Path
# path is given as argument
# parser = argparse.ArgumentParser()
# parser.add_argument('path', help='path to the compressed archive')
# args = parser.parse_args()
# path=args.path
# path = 'traces/npz/sm64_castle_idle.npz'
path = 'traces/npz/sm64_castle_jumping.npz'
# path = 'traces/npz/t3d_17_culling_with_audio.npz'

# Load the compressed archive created by the previous script
npz = np.load(path)          # or the path you saved to
# The structured array is stored under the key 'data'

# names=["frame", "vaddr", "address", "tag", "blocksize"],

arr = npz["data"]
arr = arr[int(arr.shape[0]*0.1):] # skip startup noise before a save state was loaded

uniq, counts = np.unique_counts(arr["tag"])
print(f"Unique tag counts")
for value, count in zip(uniq, counts):
    print(f"  0x{value:08x} {count}")

print()

# plot address histogram
import matplotlib.pyplot as plt

fig, ax = plt.subplots()
ax.hist(arr['address'], bins=100)
ax.set_title(f"Address histogram\n for '{Path(path).name}'")
ax.set_xlabel("Address")
ax.set_ylabel("Count")
# log y axis
ax.set_yscale('log')
plt.show()
