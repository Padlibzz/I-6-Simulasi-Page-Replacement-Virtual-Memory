#!/usr/bin/env python3
"""Simulasi algoritma page replacement FIFO, LRU, dan Optimal (I-6)."""

import argparse
from collections import deque

NIM = "250660121036"
NIM_REFS = [int(c) for c in NIM]
BELADY_CLASSIC = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
BELADY_4_5 = [1, 2, 3, 4, 5, 1, 2, 3, 6, 1, 2, 3, 4, 5, 6]


def simulasi_fifo(refs, frames):
    mem, queue = [], deque()
    trace, faults = [], 0
    for i, p in enumerate(refs, 1):
        if p in mem:
            trace.append((i, p, "HIT", "-", list(mem)))
            continue
        faults += 1
        evicted = "-"
        if len(mem) < frames:
            mem.append(p)
        else:
            evicted = queue.popleft()
            mem[mem.index(evicted)] = p
        queue.append(p)
        trace.append((i, p, "FAULT", str(evicted), list(mem)))
    return trace, summary(refs, faults)


def simulasi_lru(refs, frames):
    mem, last_used = [], {}
    trace, faults = [], 0
    for i, p in enumerate(refs, 1):
        if p in mem:
            last_used[p] = i
            trace.append((i, p, "HIT", "-", list(mem)))
            continue
        faults += 1
        evicted = "-"
        if len(mem) < frames:
            mem.append(p)
        else:
            victim = min(mem, key=lambda x: last_used[x])
            evicted = victim
            mem[mem.index(victim)] = p
        last_used[p] = i
        trace.append((i, p, "FAULT", str(evicted), list(mem)))
    return trace, summary(refs, faults)


def simulasi_optimal(refs, frames):
    """Jika lebih dari satu halaman tak dipakai lagi, buang yang paling lama masuk memori."""
    mem, loaded_at = [], {}
    trace, faults = [], 0
    for i, p in enumerate(refs, 1):
        if p in mem:
            trace.append((i, p, "HIT", "-", list(mem)))
            continue
        faults += 1
        evicted = "-"
        if len(mem) < frames:
            mem.append(p)
        else:
            def next_use(page):
                try:
                    return refs.index(page, i)
                except ValueError:
                    return float("inf")

            victim = max(mem, key=lambda x: (next_use(x), -loaded_at[x]))
            evicted = victim
            mem[mem.index(victim)] = p
            del loaded_at[victim]
        loaded_at[p] = i
        trace.append((i, p, "FAULT", str(evicted), list(mem)))
    return trace, summary(refs, faults)


def summary(refs, faults):
    total = len(refs)
    hits = total - faults
    return {
        "total": total,
        "faults": faults,
        "hits": hits,
        "fault_rate": faults / total * 100,
        "hit_ratio": hits / total * 100,
    }


def print_trace(title, trace, stats, frames):
    print(f"\n[{title}] ({frames} frame)")
    header = " t | ref | " + " ".join(f"F{k}" for k in range(1, frames + 1)) + " | korban | status"
    print(header)
    print("-" * len(header))
    for t, ref, status, ev, snap in trace:
        padded = snap + ["-"] * (frames - len(snap))
        cols = " ".join(f"{str(x):>2}" for x in padded)
        mark = "F" if status == "FAULT" else "H"
        print(f"{t:>2} |  {ref}  | {cols} |   {ev:>2}   | {mark} ({status})")
    print(
        f"Total: {stats['faults']} fault, {stats['hits']} hit "
        f"| fault rate = {stats['fault_rate']:.2f}% | hit ratio = {stats['hit_ratio']:.2f}%"
    )


def print_compact_trace(title, refs, trace, stats, frames):
    print(f"\n[{title}] ({frames} frame)")
    print("  t  : " + " ".join(f"{i:>2}" for i in range(1, len(refs) + 1)))
    print(" ref : " + " ".join(f"{r:>2}" for r in refs))
    print(" " + "-" * (6 + 3 * len(refs)))
    for f in range(frames):
        row = [str(snap[f]) if f < len(snap) else "-" for _, _, _, _, snap in trace]
        print(f" F{f+1}  : " + " ".join(f"{x:>2}" for x in row))
    st = ["F" if s == "FAULT" else "H" for _, _, s, _, _ in trace]
    print(" sts : " + " ".join(f"{x:>2}" for x in st))
    ev = [e for _, _, _, e, _ in trace]
    print(" out : " + " ".join(f"{x:>2}" for x in ev))
    print(
        f" => {stats['faults']} fault, {stats['hits']} hit "
        f"(fault rate {stats['fault_rate']:.2f}%, hit ratio {stats['hit_ratio']:.2f}%)"
    )


def run_nim(frames_filter=None):
    frame_list = [frames_filter] if frames_filter else [4, 5]
    print(f"NIM             : {NIM}")
    print(f"Reference string: {' '.join(map(str, NIM_REFS))} (panjang={len(NIM_REFS)}, unik={sorted(set(NIM_REFS))})")
    print("Tie-break OPT   : halaman paling lama masuk memori dipilih lebih dulu")
    for f in frame_list:
        for name, fn in [("FIFO", simulasi_fifo), ("LRU", simulasi_lru), ("Optimal", simulasi_optimal)]:
            tr, st = fn(NIM_REFS, f)
            print_compact_trace(name, NIM_REFS, tr, st, f)


def run_belady():
    print("=== Uji Belady's Anomaly ===")
    print(f"\n1) String NIM: {' '.join(map(str, NIM_REFS))}")
    print("   Frame | FIFO | LRU | Optimal")
    print("   ------|------|-----|--------")
    for f in [2, 3, 4, 5, 6]:
        ff = simulasi_fifo(NIM_REFS, f)[1]["faults"]
        fl = simulasi_lru(NIM_REFS, f)[1]["faults"]
        fo = simulasi_optimal(NIM_REFS, f)[1]["faults"]
        print(f"     {f}   |  {ff:>2}  |  {fl:>2} |   {fo:>2}")
    print("   Kesimpulan: anomali tidak muncul pada string NIM (FIFO turun monoton).")

    print(f"\n2) String klasik Belady: {' '.join(map(str, BELADY_CLASSIC))}")
    for f in [3, 4]:
        tr, st = simulasi_fifo(BELADY_CLASSIC, f)
        print_compact_trace("FIFO Klasik", BELADY_CLASSIC, tr, st, f)
    print(
        f"   Perbandingan 3->4: FIFO {simulasi_fifo(BELADY_CLASSIC, 3)[1]['faults']} -> "
        f"{simulasi_fifo(BELADY_CLASSIC, 4)[1]['faults']} (ANOMALI +1) | "
        f"LRU {simulasi_lru(BELADY_CLASSIC, 3)[1]['faults']} -> "
        f"{simulasi_lru(BELADY_CLASSIC, 4)[1]['faults']} | "
        f"OPT {simulasi_optimal(BELADY_CLASSIC, 3)[1]['faults']} -> "
        f"{simulasi_optimal(BELADY_CLASSIC, 4)[1]['faults']}"
    )

    print(f"\n3) Uji tambahan 4->5 frame: {' '.join(map(str, BELADY_4_5))}")
    f4, f5 = simulasi_fifo(BELADY_4_5, 4)[1]["faults"], simulasi_fifo(BELADY_4_5, 5)[1]["faults"]
    l4, l5 = simulasi_lru(BELADY_4_5, 4)[1]["faults"], simulasi_lru(BELADY_4_5, 5)[1]["faults"]
    o4, o5 = simulasi_optimal(BELADY_4_5, 4)[1]["faults"], simulasi_optimal(BELADY_4_5, 5)[1]["faults"]
    print(f"   Perbandingan 4->5: FIFO {f4} -> {f5} (ANOMALI +1) | LRU {l4} -> {l5} | OPT {o4} -> {o5}")


def run_verify():
    assert simulasi_fifo(NIM_REFS, 4)[1]["faults"] == 7
    assert simulasi_lru(NIM_REFS, 4)[1]["faults"] == 8
    assert simulasi_optimal(NIM_REFS, 4)[1]["faults"] == 6
    assert simulasi_fifo(NIM_REFS, 5)[1]["faults"] == 6
    assert simulasi_lru(NIM_REFS, 5)[1]["faults"] == 6
    assert simulasi_optimal(NIM_REFS, 5)[1]["faults"] == 6

    nim_fifo = [simulasi_fifo(NIM_REFS, f)[1]["faults"] for f in [2, 3, 4, 5, 6]]
    assert nim_fifo == [9, 9, 7, 6, 6], nim_fifo

    assert simulasi_fifo(BELADY_CLASSIC, 3)[1]["faults"] == 9
    assert simulasi_fifo(BELADY_CLASSIC, 4)[1]["faults"] == 10
    assert simulasi_fifo(BELADY_CLASSIC, 4)[1]["faults"] > simulasi_fifo(BELADY_CLASSIC, 3)[1]["faults"]
    assert simulasi_lru(BELADY_CLASSIC, 3)[1]["faults"] == 10
    assert simulasi_lru(BELADY_CLASSIC, 4)[1]["faults"] == 8
    assert simulasi_optimal(BELADY_CLASSIC, 3)[1]["faults"] == 7
    assert simulasi_optimal(BELADY_CLASSIC, 4)[1]["faults"] == 6

    assert simulasi_fifo(BELADY_4_5, 4)[1]["faults"] == 11
    assert simulasi_fifo(BELADY_4_5, 5)[1]["faults"] == 12
    assert simulasi_lru(BELADY_4_5, 4)[1]["faults"] == 12
    assert simulasi_lru(BELADY_4_5, 5)[1]["faults"] == 9
    assert simulasi_optimal(BELADY_4_5, 4)[1]["faults"] == 8
    assert simulasi_optimal(BELADY_4_5, 5)[1]["faults"] == 7
    print("VERIFY OK: semua hasil simulasi NIM dan Belady sesuai ekspektasi.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["nim", "belady"], default="nim")
    parser.add_argument("--frames", type=int, choices=[4, 5])
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.verify:
        run_verify()
    elif args.mode == "nim":
        run_nim(args.frames)
    else:
        run_belady()


if __name__ == "__main__":
    main()
