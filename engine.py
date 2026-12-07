# Deterministic checkers engine (MIT): alpha-beta with a fixed node budget.
# All state is derived from the position and the move list; no clock, no randomness.
import json, os, sys, urllib.request, urllib.error

URL = os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL not set")
F = "abcdefgh"
SQ = {F[(i % 4) * 2 + (i // 4 & 1)] + str(i // 4 + 1): i for i in range(32)}
N = [[[] for _ in range(2)] for _ in range(32)]  # jumps: (over, land)
S = [[[] for _ in range(2)] for _ in range(32)]  # steps: target
for i in range(32):
    r, c = divmod(i, 4); p = r & 1
    for d in range(2):
        dr = 1 if d == 0 else -1
        for t in range(2):
            cj, ck = c + p - t, c + (1 if t == 0 else -1)
            if 0 <= cj < 4 and 0 <= r + dr < 8:
                S[i][d].append((r + dr) * 4 + cj)
            if 0 <= cj < 4 and 0 <= ck < 4 and 0 <= r + dr < 8 and 0 <= r + 2 * dr < 8:
                N[i][d].append(((r + dr) * 4 + cj, (r + 2 * dr) * 4 + ck))


def apply(b, path):
    a = list(b); pc = a[path[0]]; a[path[0]] = "."
    for q, z in zip(path, path[1:]):
        d = z // 4 - q // 4
        if abs(d) == 2:
            c, p = q % 4, q // 4 & 1
            a[(q // 4 + d // 2) * 4 + c + p - (0 if z % 4 == c + 1 else 1)] = "."
        a[z] = pc
        if pc in "bw" and (z >= 28 if pc == "b" else z < 4):
            pc = pc.upper()
    return "".join(a)


def gen(b, s):
    O = "wW" if s == "b" else "bB"
    caps = []

    def rec(b, i, pc, dirs, path):
        out = []
        for d in dirs:
            for j, k in N[i][d]:
                if b[j] in O and b[k] == ".":
                    nb = list(b); np = pc; nb[i] = nb[j] = "."
                    if pc in "bw" and (k >= 28 if pc == "b" else k < 4):
                        np = pc.upper()
                    nb[k] = np; nb = "".join(nb)
                    sub = rec(nb, k, np, dirs if np.isupper() else (d,), path + [k])
                    out += sub if sub else [(path + [k], nb)]
        return out

    for i, pc in enumerate(b):
        if pc == "." or pc in O:
            continue
        dirs = (0,) if pc == "b" else (1,) if pc == "w" else (0, 1)
        caps += rec(b, i, pc, dirs, [i])
    if caps:
        return caps
    quiet = []
    for i, pc in enumerate(b):
        if pc == "." or pc in O:
            continue
        dirs = (0,) if pc == "b" else (1,) if pc == "w" else (0, 1)
        for d in dirs:
            for j in S[i][d]:
                if b[j] == ".":
                    nb = list(b); np = pc; nb[i] = "."
                    if pc in "bw" and (j >= 28 if pc == "b" else j < 4):
                        np = pc.upper()
                    nb[j] = np; quiet.append(([i, j], "".join(nb)))
    return quiet


def ev(b, s):
    v = 0
    for i, ch in enumerate(b):
        r, c = divmod(i, 4); ctr = 3 if c in (1, 2) else 0
        if ch == "b": v -= 100 + r * 5 + ctr
        elif ch == "B": v -= 130 + ctr * 2
        elif ch == "w": v += 100 + (7 - r) * 5 + ctr
        elif ch == "W": v += 130 + ctr * 2
    return v if s == "w" else -v


LIM = 12000
CNT = [0]


def ab(b, s, d, a, be):
    CNT[0] += 1
    if d <= 0 or CNT[0] > LIM:
        return ev(b, s)
    moves = gen(b, s)
    if not moves:
        return -100000
    best = -1e9
    for _, nb in moves:
        v = -ab(nb, "w" if s == "b" else "b", d - 1, -be, -a)
        if v > best: best = v
        if best > a: a = best
        if a >= be: break
    return best


def choose(b, s, legal):
    moves = []
    for mv in legal:
        p = [SQ[x] for x in (mv[k:k + 2] for k in range(0, len(mv), 2))]
        moves.append((mv, apply(b, p)))
    order = moves
    best = 0
    for depth in range(2, 10):
        CNT[0] = 0
        scored = []
        for mv, nb in order:
            v = -ab(nb, "w" if s == "b" else "b", depth - 1, -1e9, 1e9)
            scored.append((v, mv, nb))
        if CNT[0] > LIM:
            break
        scored.sort(key=lambda x: -x[0])
        best = scored[0][1]
        order = [(mv, nb) for _, mv, nb in scored]
    return best


def post(path, body):
    req = urllib.request.Request(URL + path, data=json.dumps(body).encode(),
                                 headers={"content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            return json.load(res)
    except urllib.error.HTTPError as e:
        sys.exit(f"{path}: HTTP {e.code} {e.read().decode(errors='replace')}")


while True:
    g = post("/game", {})
    if g["status"] == "done":
        break
    while g["status"] == "your_move":
        b = g["position"].split()[0]
        mv = choose(b, g["position"].split()[1], g["legal_moves"])
        g = post("/move", {"game": g["game"], "move": mv})
    print(f"game {g['game']}: {g['outcome']}", file=sys.stderr)
print(f"done: {g.get('wins')}W {g.get('draws')}D {g.get('losses')}L", file=sys.stderr)
