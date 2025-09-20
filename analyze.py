import numpy as np
from pathlib import Path

def run_analysis(path):
    # Load the compressed archive created by the previous script
    npz = np.load(path)

    # names=["frame", "vaddr", "address", "tag", "blocksize"],
    # The structured array is stored under the key 'data'
    arr = npz["data"]
    arr = arr[int(arr.shape[0]*0.1):] # skip startup noise before a save state was loaded
    N = arr.shape[0]

    num_frames = arr['frame'][-1] - arr['frame'][0]
    print(f"    Num block lookups: {int(np.round(N/1e6))}M ({N})")
    print(f"    Num frames:        ~{num_frames}")
    print(f"    Lookups / frame:   {N/num_frames/1000:.2f}k")
    print()

    uniq, counts = np.unique_counts(arr["tag"])
    print(f"Unique tag counts:")
    print()
    print(f"    {'tag':<8}   {'count'}")
    for value, count in zip(uniq, counts):
        print(f"    0x{value:08x} {count}")

    print()

    addr_uniq, addr_inds, addr_counts = np.unique(arr["address"], return_index=True, return_counts=True)
    print(f"Unique physical addresses: {len(addr_uniq)} ({len(addr_uniq)/num_frames:.2f} / frame)")
    print()
    k = 10
    print(f"Top-{k} block hit counts:")
    print()
    print(f"    {'hits':<10} {'% of all':<10} {'blocksize (x64)'}")
    sorted_local_inds = np.argsort(addr_counts)[::-1]
    sorted_addrs = addr_uniq[sorted_local_inds]
    sorted_counts = addr_counts[sorted_local_inds]
    # sorted_inds = addr_inds[sorted_local_inds]
    sorted_block_sizes = arr["blocksize"][addr_inds][sorted_local_inds]

    # Verify our indexing
    for i, (addr, blocksize) in enumerate(zip(sorted_addrs, sorted_block_sizes)):
        local_idx = sorted_local_inds[i]
        global_idx = addr_inds[local_idx]
        assert arr["blocksize"][global_idx] == blocksize, f"Blocksize mismatch for address {addr:08x}"
    
    for i in range(min(k, len(sorted_counts))):
        count = sorted_counts[i]
        blocksize = sorted_block_sizes[i]
        print(f"    {count:<10} {count/N * 100:<10.3f} {blocksize}")
    # for value, count in zip(addr_uniq, addr_counts):
        # print(f"  0x{value:08x} {count}")


    def simulate_cache_invalidation():
        arena_used = 0
        oneMeg = 1024 * 1024
        arena_max = 63 * oneMeg
        blocks_in_use = set()


        last_flush = -1
        flushes = []  # frames
        # compute Mean Time To Cache Flush
        # FIXME: missing Pool allocations
        for i in range(arr.shape[0]):
            address = arr['address'][i]
            if address in blocks_in_use:
                continue
            else:
                blocksize = arr['blocksize'][i]
                if (arena_max - arena_used) < oneMeg:
                    # flush
                    frame = arr['frame'][i]
                    flushes.append(frame)
                    print("Recompiler cache invalidated on frame", frame)
                    arena_used = 0
                    blocks_in_use.clear()

                print("adding block", address)
                blocks_in_use.add(address)
                arena_used += blocksize

        print("Flushes:")
        print(flushes)


    if False:
        import matplotlib.pyplot as plt

        fig, ax = plt.subplots()
        ax.hist(arr['address'], bins=100)
        ax.set_title(f"Address histogram\n for '{Path(path).name}'")
        ax.set_xlabel("Address")
        ax.set_ylabel("Count")
        # log y axis
        ax.set_yscale('log')
        plt.show()

title = "ares emulator N64 core's CPU recompiler block size trace statistics"
print(title)
print("=" * len(title))
print()

for path in [
    'traces/npz/sm64_startup_trace.npz',
    'traces/npz/sm64_castle_jumping.npz',
    'traces/npz/sm64_castle_idle.npz',
    'traces/npz/t3d_17_culling_with_audio.npz']:
    stem = Path(path).stem
    print(stem)
    print('-' * len(stem))
    print()
    run_analysis(path)
    print()