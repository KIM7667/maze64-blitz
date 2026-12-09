import sys

# 64-Maze Blitz solver: exact shortest path (4-directional) per maze.
#
# Two engines, picked per maze by a cheap structural test:
#  - branch fraction = share of open cells with >= 3 open neighbours
#    (counted with whole-grid bitset masks, ~12 big-int ops).
#  - branch fraction < 0.08  ->  flat deque BFS. Corridor-like mazes
#    (serpentine, perfect mazes) need thousands of BFS layers with a
#    1-2 cell frontier; per-layer big-int work loses there, while a
#    deque visits each cell once.
#  - otherwise -> whole-grid bitset BFS: the grid is one Python int
#    (bit r*(C+1)+c, sentinel wall bit per row so shifts never wrap
#    across rows); one layer is a few big-int shifts/ors/ands, all in C.
#    A single-bit frontier is fast-forwarded by walking the unique
#    corridor chain directly instead of paying a big-int layer per cell.
#
# I/O: grading reads /input/<id>.in and writes /output/<id>.out
# (stdin is closed there); with no /input directory it falls back to
# stdin -> stdout so the public sample check works.
_TAB = bytearray(b'1' * 256)
_TAB[ord('#')] = ord('0')
_TAB = bytes(_TAB)
_TABW = bytearray(b'\x00' * 256)
_TABW[ord('#')] = 1
_TABW = bytes(_TABW)


def _deque(grid, r, c, sr, sc, er, ec):
    w = c + 2
    seen = bytearray(b'\x01' * ((r + 2) * w))
    for i, row in enumerate(grid):
        base = (i + 1) * w + 1
        seen[base:base + c] = row.translate(_TABW)
    spos = (sr + 1) * w + sc + 1
    epos = (er + 1) * w + ec + 1
    seen[spos] = 1
    q = [spos]
    qa = q.append
    head = 0
    dist = 0
    while head < len(q):
        end = len(q)
        dist += 1
        while head < end:
            u = q[head]
            head += 1
            v = u - w
            if not seen[v]:
                if v == epos:
                    return dist
                seen[v] = 1
                qa(v)
            v = u + w
            if not seen[v]:
                if v == epos:
                    return dist
                seen[v] = 1
                qa(v)
            v = u - 1
            if not seen[v]:
                if v == epos:
                    return dist
                seen[v] = 1
                qa(v)
            v = u + 1
            if not seen[v]:
                if v == epos:
                    return dist
                seen[v] = 1
                qa(v)
    return -1


def _bitset(openr, openbits, r, c, sr, sc, er, ec):
    w = c + 1
    maskc = (1 << c) - 1
    ebit = 1 << (er * w + ec)
    seen = 1 << (sr * w + sc)
    f = seen
    d = 0
    while f:
        if f.bit_count() == 1:
            freer = [0] * r
            s = seen
            for i in range(r):
                freer[i] = openr[i] & ~((s >> (i * w)) & maskc)
            p = f.bit_length() - 1
            row, col = divmod(p, w)
            touched = []
            tflag = bytearray(r)
            tflag[row] = 1
            touched.append(row)
            while True:
                fr = freer[row]
                nb = []
                if col > 0 and (fr >> (col - 1)) & 1:
                    if row == er and col - 1 == ec:
                        return d + 1
                    nb.append((row, col - 1))
                if col < c - 1 and (fr >> (col + 1)) & 1:
                    if row == er and col + 1 == ec:
                        return d + 1
                    nb.append((row, col + 1))
                if row > 0 and (freer[row - 1] >> col) & 1:
                    if row - 1 == er and col == ec:
                        return d + 1
                    nb.append((row - 1, col))
                if row < r - 1 and (freer[row + 1] >> col) & 1:
                    if row + 1 == er and col == ec:
                        return d + 1
                    nb.append((row + 1, col))
                if not nb:
                    return -1
                if len(nb) == 1:
                    row, col = nb[0]
                    freer[row] &= ~(1 << col)
                    if not tflag[row]:
                        tflag[row] = 1
                        touched.append(row)
                    d += 1
                    continue
                nf = 0
                for (br, bc) in nb:
                    freer[br] &= ~(1 << bc)
                    if not tflag[br]:
                        tflag[br] = 1
                        touched.append(br)
                    nf |= 1 << (br * w + bc)
                for tr in touched:
                    seen |= (openr[tr] & ~freer[tr]) << (tr * w)
                f = nf
                d += 1
                break
        exp = ((f << 1) | (f >> 1) | (f << w) | (f >> w)) & openbits & ~seen
        if exp & ebit:
            return d + 1
        if not exp:
            return -1
        seen |= exp
        f = exp
        d += 1
    return -1


def solve_maze(grid, r, c):
    openr = [0] * r
    sr = sc = er = ec = -1
    for i, row in enumerate(grid):
        openr[i] = int(row.translate(_TAB)[::-1], 2)
        j = row.find(b'S')
        if j >= 0:
            sr, sc = i, j
        j = row.find(b'E')
        if j >= 0:
            er, ec = i, j
    w = c + 1
    openbits = 0
    shift = 0
    for rb in openr:
        openbits |= rb << shift
        shift += w
    # branch fraction: cells with >=3 open neighbours
    a = (openbits << w) & openbits
    b = (openbits >> w) & openbits
    l = (openbits << 1) & openbits
    rr = (openbits >> 1) & openbits
    branch = (a & b & l) | (a & b & rr) | (a & l & rr) | (b & l & rr)
    if branch.bit_count() * 100 < openbits.bit_count() * 8:
        return _deque(grid, r, c, sr, sc, er, ec)
    return _bitset(openr, openbits, r, c, sr, sc, er, ec)


def solve(data):
    lines = data.split(b'\n')
    t = int(lines[0])
    idx = 1
    out = []
    for _ in range(t):
        r, c = map(int, lines[idx].split())
        idx += 1
        grid = lines[idx:idx + r]
        idx += r
        out.append(str(solve_maze(grid, r, c)))
    return '\n'.join(out) + '\n'


def main():
    import os
    # Grading mode: one /input/<id>.in file -> /output/<id>.out.
    # stdin is closed and stdout unread when grading, so a stdout-only
    # program would score nothing.
    if os.path.isdir('/input'):
        names = [n for n in os.listdir('/input') if n.endswith('.in')]
        if len(names) == 1:
            name = names[0]
            with open(os.path.join('/input', name), 'rb') as fh:
                data = fh.read()
            os.makedirs('/output', exist_ok=True)
            out_name = name[:-3] + '.out'
            with open(os.path.join('/output', out_name), 'wb') as fh:
                fh.write(solve(data).encode())
            return
    # Local/sample mode: stdin -> stdout.
    sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == '__main__':
    main()
