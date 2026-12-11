"""Fast exact minimum-spanning-tree solver.

Reads the single graph file in /input (``<id>.in``: first line ``n m``,
then m lines ``u v w`` with 0-based vertices and weights below 2**62) and
writes the MST total weight, or -1 when the graph is disconnected, to
/output/<id>.out.

Speed notes: the whole file is parsed with one C-level split/map pass,
edges are built as (weight, u, v) tuples with zip over strided slices
(also C-level), and Kruskal's algorithm then only walks the sorted
edges until the tree is complete. Union-find uses iterative path
halving plus union by size, so no recursion and near-constant finds
even on a 50,000-vertex chain. Weights and the total stay exact Python
integers throughout, so answers past 2**63 are written in full.
"""

import os


def solve(data):
    nums = list(map(int, data.split()))
    n = nums[0]
    if n == 1:
        return 0
    if nums[1] < n - 1:
        return -1  # too few edges to connect n vertices
    # Strided slices pull the three columns apart in C; zip reassembles
    # them as (w, u, v) so a plain tuple sort orders by weight first.
    edges = list(zip(nums[4::3], nums[2::3], nums[3::3]))
    edges.sort()

    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1

    for w, u, v in edges:
        # Find u's root with path halving.
        ru = u
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        # Find v's root the same way.
        rv = v
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru == rv:
            continue  # loop, or an edge inside one component
        if size[ru] < size[rv]:
            ru, rv = rv, ru
        parent[rv] = ru
        size[ru] += size[rv]
        total += w
        taken += 1
        if taken == need:
            return total
    return -1


def main():
    name = next(f for f in os.listdir("/input") if f.endswith(".in"))
    with open("/input/" + name, "rb") as f:
        answer = solve(f.read())
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + name[:-3] + ".out", "w", encoding="utf-8") as f:
        f.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
