"""Independent verifier for rect2 certificates (CERTIFICATES.md section 3).

It shares no search code with rect2.c. It
  1. rebuilds the cell's query rectangles from actual subspace membership (rect_checks.factors, which asserts the
     rectangular factorization state by state) and checks that the solver's input lists the same rectangles;
  2. checks that every group element the certificate may use (translations of Omega_0 and the Lambda0 list) is a
     product of bijections that maps the family of query rectangles onto itself;
  3. checks every certificate node: product >= K; budget 0, or every informative query is either refuted by a legal
     response whose image under the recorded symmetry equals a node of budget exactly t - 1, or is the image of
     another query under a recorded symmetry fixing the node (chains allowed, pointing to smaller indices);
  4. checks that the root is the full rectangle at the claimed budget.
Soundness rests on: rectangle responses are truthful (RECTANGLE.md Theorem 2.1), the useless-query lemma and symmetry
invariance (CERTIFICATES.md section 3), and well-founded induction on the budget.
Usage: python verify_cert.py n q "profiles" solver_input certificate
"""
import os, sys, ast, time, runpy, math
here = os.path.dirname(os.path.abspath(__file__))
RC = runpy.run_path(os.path.join(here, 'rect_checks.py'), run_name='lib')

def main(n, q, profs, inp, certf):
    t0 = time.time()
    sizes, rects, checked, rows, sub = RC['factors'](n, q, profs)
    h = len(sizes)
    tok = open(inp).read().split()
    pos = 0
    def nxt():
        nonlocal pos; pos += 1; return tok[pos - 1]
    assert int(nxt()) == h and [int(nxt()) for _ in range(h)] == sizes
    M = int(nxt()); assert M == len(rects)
    given = [[nxt() for _ in range(h)] for _ in range(M)]
    assert given == [list(r) for r in rects], 'solver input does not match the geometric query family'
    assert nxt() == 'SUB'
    SUB = [[int(nxt()) for _ in range(sizes[0])] for _ in range(sizes[0])]
    assert SUB == sub
    assert nxt() == 'LAMBDA'; NL = int(nxt())
    LAM = [[[int(nxt()) for _ in range(sizes[f])] for f in range(h)] for _ in range(NL)]
    def tomask(strs): return tuple(int(s[::-1], 2) for s in strs)
    QS = [tomask(r) for r in rects]; QSET = set(QS)
    def perm_mask(m, p):
        o = 0
        while m:
            b = m & -m; i = b.bit_length() - 1; o |= 1 << p[i]; m ^= b
        return o
    def apply(A, l, a):
        out = []
        for f in range(h):
            p = LAM[l][f] if l >= 0 else list(range(sizes[f]))
            if f == 0 and a >= 0: p = [SUB[x][a] for x in p]
            out.append(perm_mask(A[f], p))
        return tuple(out)
    # 2. group checks
    for l in range(NL):
        for f in range(h): assert sorted(LAM[l][f]) == list(range(sizes[f]))
        assert {apply(Qr, l, -1) for Qr in QS} == QSET, f'Lambda element {l} does not preserve the queries'
    for a in range(sizes[0]):
        assert sorted(SUB[x][a] for x in range(sizes[0])) == list(range(sizes[0]))
        assert {apply(Qr, -1, a) for Qr in QS} == QSET, f'translation {a} does not preserve the queries'
    tg = time.time() - t0
    # 3. certificate
    lines = open(certf).read().split('\n')
    hd = lines[0].split(); K = int(hd[2]); T = int(hd[4]); root = int(hd[6]); rl, ra = int(hd[8]), int(hd[9]); nn = int(hd[11])
    nodes = {}; i = 1
    while i < len(lines) and lines[i]:
        p = lines[i].split(); assert p[0] == 'N'
        nid, t = int(p[1]), int(p[2]); A = tomask(p[3:3 + h]); nr, ns = int(p[3 + h]), int(p[4 + h])
        recs = [list(map(int, lines[i + 1 + j].split()[1:])) for j in range(nr)]
        syms = [list(map(int, lines[i + 1 + nr + j].split()[1:])) for j in range(ns)]
        nodes[nid] = (t, A, recs, syms); i += 1 + nr + ns
    assert len(nodes) == nn
    def pc(x): return bin(x).count('1')
    def prod(A): return math.prod(pc(x) for x in A)
    def resp(A, qi, r):
        Qr = QS[qi]
        if r == 0:
            o = tuple(a & b for a, b in zip(A, Qr)); return o if all(o) else None
        f = r - 1; o = list(A); o[f] = A[f] & ~Qr[f]; return tuple(o) if o[f] else None
    nrec = nsym = 0
    for nid, (t, A, recs, syms) in nodes.items():
        assert prod(A) >= K, f'node {nid}: product below K'
        if t == 0: continue
        refuted = {}
        for qi, r, child, cl, ca in recs:
            C = resp(A, qi, r); assert C is not None, f'node {nid}: illegal response'
            ct, cA, _, _ = nodes[child]
            assert ct == t - 1, f'node {nid}: child budget'
            assert apply(C, cl, ca) == cA, f'node {nid}: child does not match under the recorded symmetry'
            refuted[qi] = True; nrec += 1
        via = {}
        for qi, rep, gl, ga in syms:
            assert rep < qi and apply(A, gl, ga) == A, f'node {nid}: symmetry does not fix the node'
            assert apply(QS[rep], gl, ga) == QS[qi], f'node {nid}: symmetry does not map the query'
            via[qi] = rep; nsym += 1
        for qi in range(M):
            useless = any((lambda o: o is not None and o == A)(resp(A, qi, r)) for r in range(h + 1))
            if useless: continue
            x = qi
            while x in via: x = via[x]
            assert x in refuted, f'node {nid}: informative query {qi} not covered'
    # 4. root
    full = tuple((1 << sizes[f]) - 1 for f in range(h))
    assert apply(full, rl, ra) == nodes[root][1] and nodes[root][0] == T
    tv = time.time() - t0
    print(f'VERIFIED: rectangular adversary forces >= {K} states after {T} queries; {nn} nodes, {nrec} refutations, '
          f'{nsym} symmetry links; group checks {tg:.1f} s, total {tv:.1f} s')

if __name__ == '__main__':
    main(int(sys.argv[1]), int(sys.argv[2]), ast.literal_eval(sys.argv[3]), sys.argv[4], sys.argv[5])
