#!/usr/bin/env python3
"""64-Maze Blitz: fastest Python solver.

Reads the batch of mazes from /input/<id>.in and writes one answer line
per maze to /output/<id>.out, per the kit (competition.yaml / RULES.txt).
Standard input/output are NOT used in grading.

Algorithm: bidirectional breadth-first search, layer by layer, over a
flat grid padded with walls, so neighbour checks need no bounds tests.
The smaller frontier is expanded each round; walls are pre-marked
visited so the hot loop needs one test per neighbour. Stdlib only,
no network, no subprocess.
"""

import os

INPUT_DIR = "/input"
OUTPUT_DIR = "/output"
WALL = 35  # ord('#')
START = 83  # ord('S')
EXIT = 69  # ord('E')
_WALL_MARK = bytes(3 if i == WALL else 0 for i in range(256))  # walls=3, distinct from side flags 1/2


def solve_one(rows, nrows, ncols):
    """Minimum 4-directional steps from 'S' to 'E', or -1 if unreachable."""
    # Flat grid padded with a wall border: width = ncols + 2.
    w = ncols + 2
    grid = bytearray(b"#" * (w * (nrows + 2)))
    start = -1
    goal = -1
    for r in range(nrows):
        row = rows[r]
        base = (r + 1) * w + 1
        grid[base:base + ncols] = row
        s = row.find(b"S")
        if s != -1:
            start = base + s
        e = row.find(b"E")
        if e != -1:
            goal = base + e
    if start < 0 or goal < 0:
        return -1

    # Walls are pre-marked visited (C-speed translate), so the hot loop
    # needs only one visited test per neighbour instead of two tests.
    # Bidirectional BFS: expand the smaller frontier one level at a time.
    # When the frontiers meet, the minimum candidate over the finished
    # level is the shortest path (any candidate in a level is >= the
    # optimum, and the optimum's crossing cell is met in that same level).
    seen = bytearray(grid.translate(_WALL_MARK))
    dist_s = [-1] * len(grid)
    dist_e = [-1] * len(grid)
    seen[start] = 1
    seen[goal] = 2
    dist_s[start] = 0
    dist_e[goal] = 0
    q_s = [start]
    q_e = [goal]
    head_s = 0
    head_e = 0
    level_s = 0
    level_e = 0
    append_s = q_s.append
    append_e = q_e.append
    while head_s < len(q_s) and head_e < len(q_e):
        if len(q_s) - head_s <= len(q_e) - head_e:
            level_s += 1
            end = len(q_s)
            best = -1
            while head_s < end:
                cur = q_s[head_s]
                head_s += 1
                nxt = cur - 1
                v = seen[nxt]
                if v == 0:
                    seen[nxt] = 1
                    dist_s[nxt] = level_s
                    append_s(nxt)
                elif v == 2:
                    cand = level_s + dist_e[nxt]
                    if best < 0 or cand < best:
                        best = cand
                nxt = cur + 1
                v = seen[nxt]
                if v == 0:
                    seen[nxt] = 1
                    dist_s[nxt] = level_s
                    append_s(nxt)
                elif v == 2:
                    cand = level_s + dist_e[nxt]
                    if best < 0 or cand < best:
                        best = cand
                nxt = cur - w
                v = seen[nxt]
                if v == 0:
                    seen[nxt] = 1
                    dist_s[nxt] = level_s
                    append_s(nxt)
                elif v == 2:
                    cand = level_s + dist_e[nxt]
                    if best < 0 or cand < best:
                        best = cand
                nxt = cur + w
                v = seen[nxt]
                if v == 0:
                    seen[nxt] = 1
                    dist_s[nxt] = level_s
                    append_s(nxt)
                elif v == 2:
                    cand = level_s + dist_e[nxt]
                    if best < 0 or cand < best:
                        best = cand
            if best >= 0:
                return best
        else:
            level_e += 1
            end = len(q_e)
            best = -1
            while head_e < end:
                cur = q_e[head_e]
                head_e += 1
                nxt = cur - 1
                v = seen[nxt]
                if v == 0:
                    seen[nxt] = 2
                    dist_e[nxt] = level_e
                    append_e(nxt)
                elif v == 1:
                    cand = level_e + dist_s[nxt]
                    if best < 0 or cand < best:
                        best = cand
                nxt = cur + 1
                v = seen[nxt]
                if v == 0:
                    seen[nxt] = 2
                    dist_e[nxt] = level_e
                    append_e(nxt)
                elif v == 1:
                    cand = level_e + dist_s[nxt]
                    if best < 0 or cand < best:
                        best = cand
                nxt = cur - w
                v = seen[nxt]
                if v == 0:
                    seen[nxt] = 2
                    dist_e[nxt] = level_e
                    append_e(nxt)
                elif v == 1:
                    cand = level_e + dist_s[nxt]
                    if best < 0 or cand < best:
                        best = cand
                nxt = cur + w
                v = seen[nxt]
                if v == 0:
                    seen[nxt] = 2
                    dist_e[nxt] = level_e
                    append_e(nxt)
                elif v == 1:
                    cand = level_e + dist_s[nxt]
                    if best < 0 or cand < best:
                        best = cand
            if best >= 0:
                return best
    return -1


def main():
    names = os.listdir(INPUT_DIR)
    in_path = os.path.join(INPUT_DIR, names[0])
    with open(in_path, "rb") as fh:
        data = fh.read()
    tokens = data.split()
    t = int(tokens[0])
    pos = 1
    out_lines = []
    for _ in range(t):
        nrows = int(tokens[pos])
        ncols = int(tokens[pos + 1])
        pos += 2
        rows = tokens[pos:pos + nrows]
        pos += nrows
        out_lines.append(str(solve_one(rows, nrows, ncols)))
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    stem = os.path.splitext(names[0])[0]
    with open(os.path.join(OUTPUT_DIR, stem + ".out"), "wb") as fh:
        fh.write(("\n".join(out_lines) + "\n").encode())


if __name__ == "__main__":
    main()
