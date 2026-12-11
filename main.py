"""Minimum spanning tree solver for make.fun bounty
u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa

Reads one undirected weighted graph from the single .in file in
$MAKEFUN_INPUT_DIR (or /input) and writes the total weight of a minimum
spanning tree to $MAKEFUN_OUTPUT_DIR/<id>.out (or /output), or -1 when the
graph is not connected.

Method: Kruskal's algorithm. Edges are parsed in one pass and packed into
single integers (weight in the high bits, the two endpoints below it: the
spec caps weights under 2^62 and vertices under 50,000, so 16 bits each is
plenty), which sorts faster than tuples. Edges are taken greedily with a
union-find (path halving, union by size) until the tree holds n - 1 edges.
Weights are exact Python integers, so totals past 2^63 are written in full.
"""

import os
import sys


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return "-1"
    n = nums[0]
    m = nums[1] if len(nums) > 1 else 0
    if n <= 1:
        return "0"
    if m < n - 1:
        return "-1"
    rest = nums[2:2 + 3 * m]
    # Edges packed as single ints: weight << 32 | u << 16 | v. Sorting ints
    # beats sorting (weight, u, v) tuples, and the weight falls back out
    # with one shift when the edge is taken.
    edges = [(w << 32) | (u << 16) | v
             for u, v, w in zip(rest[0::3], rest[1::3], rest[2::3])]
    edges.sort()
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for e in edges:
        u = (e >> 16) & 0xFFFF
        v = e & 0xFFFF
        # find(u) with path halving
        ru = u
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = v
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += e >> 32
            taken += 1
            if taken == need:
                return str(total)
    return "-1"


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    if len(sys.argv) >= 3:
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        names = [nm for nm in os.listdir(in_dir) if nm.endswith('.in')]
        names.sort()
        in_path = os.path.join(in_dir, names[0])
        stem = names[0][:-3]
        out_path = os.path.join(out_dir, stem + '.out')
    with open(in_path, 'rb') as fh:
        data = fh.read()
    ans = solve(data)
    os.makedirs(os.path.dirname(out_path) or '.', exist_ok=True)
    with open(out_path, 'w') as fh:
        fh.write(ans)
        fh.write('\n')


if __name__ == '__main__':
    main()
