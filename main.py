# Tiny checkers engine (English draughts): negamax alpha-beta, transposition
# table, capture quiescence.
import json, os
from urllib.request import Request, urlopen
U = os.environ["MAKEFUN_ENV_URL"]
S = [[-1] * 4 for _ in range(32)]
for q in range(32):
 r, f = q >> 2, ((q & 3) << 1) | ((q >> 2) & 1)
 for d in range(4):
  r1, f1 = r + (1 if d < 2 else -1), f + (-1 if d % 2 == 0 else 1)
  if 0 <= r1 < 8 and 0 <= f1 < 8:
   S[q][d] = r1 * 4 + (f1 >> 1)
NM = ["abcdefgh"[((q & 3) << 1) | ((q >> 2) & 1)] + str((q >> 2) + 1) for q in range(32)]
ADV = [4, 3, 6, 10, 15, 21, 28, 0]
CEN = [0, 1, 3, 4, 4, 3, 1, 0]
TT = {}
N = [0, 0]

class AB(Exception):
 pass

def dr(p, sd):
 return range(4) if p in (2, 4) else ((0, 1) if sd == "b" else (2, 3))

def caps(B, q, p, sd, path, out):
 n0 = len(out)
 for d in dr(p, sd):
  m = S[q][d]
  l = S[m][d] if m >= 0 else -1
  if l < 0 or B[l] or not B[m] or (B[m] <= 2) == (sd == "b"):
   continue
  t = B[m]
  B[q], B[m], B[l] = 0, 0, p
  path.append(l)
  if p in (1, 3) and (l >> 2) == (7 if p == 1 else 0):
   out.append(tuple(path))
  else:
   caps(B, l, p, sd, path, out)
  path.pop()
  B[q], B[m], B[l] = p, t, 0
 if len(out) == n0 and len(path) > 1:
  out.append(tuple(path))

def gen(B, sd):
 out = []
 for q in range(32):
  p = B[q]
  if p and (p <= 2) == (sd == "b"):
   caps(B, q, p, sd, [q], out)
 if out:
  return out, True
 for q in range(32):
  p = B[q]
  if p and (p <= 2) == (sd == "b"):
   for d in dr(p, sd):
    t = S[q][d]
    if t >= 0 and not B[t]:
     out.append((q, t))
 return out, False

def do(B, mv):
 p = B[mv[0]]
 tk = []
 B[mv[0]] = 0
 for a, b in zip(mv, mv[1:]):
  if abs((a >> 2) - (b >> 2)) == 2:
   m = [S[a][d] for d in range(4) if S[a][d] >= 0 and S[S[a][d]][d] == b][0]
   tk.append((m, B[m]))
   B[m] = 0
 cr = (p == 1 and (mv[-1] >> 2) == 7) or (p == 3 and (mv[-1] >> 2) == 0)
 B[mv[-1]] = p + 1 if cr else p
 return tk, cr

def un(B, mv, u):
 tk, cr = u
 p = B[mv[-1]]
 B[mv[-1]] = 0
 B[mv[0]] = p - 1 if cr else p
 for m, v in tk:
  B[m] = v

def ev(B):
 s = 0
 for q in range(32):
  p = B[q]
  r, f = q >> 2, ((q & 3) << 1) | ((q >> 2) & 1)
  if p == 1:
   s += 100 + ADV[r] + CEN[f] - (2 if f in (0, 7) and r else 0)
  elif p == 2:
   s += 180 + CEN[f] + CEN[r] - 4
  elif p == 3:
   s -= 100 + ADV[7 - r] + CEN[7 - f] - (2 if f in (0, 7) and r < 7 else 0)
  elif p == 4:
   s -= 180 + CEN[7 - f] + CEN[7 - r] - 4
 return s

def sr(B, sd, dep, a, b, ncp, ply):
 if ncp >= 40:
  return 0
 N[0] += 1
 if N[0] > N[1]:
  raise AB
 mvs, ic = gen(B, sd)
 if not mvs:
  return -100000 + ply
 if dep <= 0 and not ic:
  v = ev(B)
  return v if sd == "b" else -v
 tm = None
 e = TT.get((bytes(B), sd))
 if e:
  ed, evv, ef, em = e
  if ed >= dep:
   if ef == 0:
    return evv
   if ef == 1:
    a = max(a, evv)
   else:
    b = min(b, evv)
   if a >= b:
    return evv
  tm = em
 op = "w" if sd == "b" else "b"
 mvs.sort(key=lambda mv: (mv != tm, -len(mv) if ic else 0))
 bst, bm, fl = -200000, mvs[0], 2
 nd = max(dep - 1, 0)
 for mv in mvs:
  u = do(B, mv)
  try:
   sc = -sr(B, op, nd, -b, -a, 0 if ic else ncp + 1, ply + 1)
  finally:
   un(B, mv, u)
  if sc > bst:
   bst, bm = sc, mv
  if sc > a:
   a, fl = sc, 0
  if a >= b:
   fl = 1
   break
 TT[(bytes(B), sd)] = (dep, bst, fl, bm)
 return bst

def choose(B, sd, ncp):
 mvs, ic = gen(B, sd)
 if len(mvs) == 1:
  return mvs[0]
 pc = sum(1 for p in B if p)
 N[1] = 9000 * (2 if pc <= 10 else 1) // (2 if ncp >= 25 else 1)
 N[0] = 0
 bst = mvs[0]
 for dep in range(1, 16):
  try:
   sr(B, sd, dep, -200000, 200000, ncp, 0)
  except AB:
   break
  e = TT.get((bytes(B), sd))
  if e:
   bst = e[3]
 return bst

def post(p, b):
 r = urlopen(Request(U + p, data=json.dumps(b).encode()))
 return json.load(r)

while True:
 g = post("/game", {})
 if g["status"] == "done":
  break
 while g["status"] == "your_move":
  f = g["position"].split()
  B = [".bBwW".index(c) for c in f[0]]
  mv = "".join(NM[q] for q in choose(B, f[1], int(f[2])))
  if mv not in g["legal_moves"]:
   mv = g["legal_moves"][0]
  g = post("/move", {"game": g["game"], "move": mv})
