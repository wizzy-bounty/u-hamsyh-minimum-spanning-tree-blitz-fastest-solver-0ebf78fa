"""Exact minimum spanning tree total, tuned for CPU time.

Kruskal over edges packed into single integers (weight << 17 | index,
index < 100000 < 2**17), so the sort is one C-level integer sort and
weights stay exact Python integers of any size. Input numbers are
parsed by the C JSON scanner after turning separators into commas,
which beats split()+int() on these files; a plain fallback covers
anything the scanner rejects. Union-find is iterative with path
halving and union by size, and stops as soon as the tree is complete.
"""
import os
from itertools import repeat

from _json import make_scanner


class _Ctx:
    object_hook = None
    object_pairs_hook = None
    parse_int = int
    parse_float = float
    parse_constant = float
    strict = True
    memo = {}


_SCAN = make_scanner(_Ctx())
_TABLE = bytes.maketrans(b" \n", b",,")


def solve(data):
    # Header first: two cheap finds can settle trivial cases without
    # parsing the whole file.
    sp1 = data.find(b" ")
    n = int(data[:sp1])
    if n == 1:
        return 0
    sp2 = data.find(b"\n", sp1)
    m = int(data[sp1 + 1:sp2])
    if m < n - 1:
        return -1
    try:
        nums = _SCAN(
            (b"[" + data.translate(_TABLE).rstrip(b",") + b"]").decode(), 0
        )[0]
    except Exception:
        nums = list(map(int, data.split()))
    weights = nums[4::3]
    packed = list(
        map(int.__or__, map(int.__lshift__, weights, repeat(17)), range(m))
    )
    packed.sort()
    us = nums[2::3]
    vs = nums[3::3]
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for edge in packed:
        i = edge & 131071
        ru = us[i]
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = vs[i]
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += edge >> 17
            taken += 1
            if taken == need:
                return total
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answer = solve(data)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
