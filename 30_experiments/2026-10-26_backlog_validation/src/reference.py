"""Independent arbitrary-precision/field reference. Never imports the C++ engine."""
from functools import lru_cache
from itertools import combinations
from math import gcd


@lru_cache(None)
def columns(code, g, parent=None):
    full = parent or g
    if code == "P":
        data = [(1, i, i*i) for i in range(1, g+1)]
    elif code == "M":
        ts = list(range(-full//2, 0)) if full % 2 == 0 else list(range(-(full//2), 0))
        ts += list(range(1, full//2+1))
        if full % 2:
            ts.append(-(full//2+1))
        data = [(1, t, 2*t*t+t+1) for t in sorted(ts)[:g]]
    else:
        b = 7 if full in (29, 32) else 1
        while True:
            pairs = [(u, v) for u in range(1, b+1) for v in range(1, b+1)
                     if u != v and gcd(u, v) == 1]
            if full == 29:
                pairs = [p for p in pairs if p not in ((1,7),(7,1),(2,7),(7,2),(3,7))]
            if full == 32:
                pairs = [p for p in pairs if p not in ((6,7),(7,6))]
            if len(pairs) >= full:
                break
            b += 1
        if full not in (29,32):
            pairs.sort(key=lambda p: (abs(p[0]*(p[0]-p[1]))+abs(p[1]*(p[0]-p[1]))+p[0]*p[1],
                                      p[0]+p[1], *p))
        data = [(u*(u-v), v*(u-v), u*v) for u,v in pairs[:g]]
    return tuple(data + [(-1,0,0), (0,-1,0), (0,0,-1)])


def determinant(a,b,c):
    return (a[0]*(b[1]*c[2]-b[2]*c[1])
            -a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]))


def syndrome(h, values):
    return tuple(sum(c[a]*v for c,v in zip(h,values)) for a in range(3))


def decode(h, values, erased=None):
    """Exact direction lookup, using normalized integer equations rather than C++ cross-products."""
    values = list(values)
    s = syndrome(h,values)
    if erased is None and s == (0,0,0):
        return "PASS", values
    choices = []
    for j in (range(len(h)) if erased is None else [erased]):
        pivot = next(a for a in range(3) if h[j][a])
        delta, remainder = divmod(s[pivot],h[j][pivot])
        if remainder == 0 and tuple(delta*x for x in h[j]) == s and (delta or erased is not None):
            choices.append((j,delta))
    if len(choices) != 1:
        return "DUE",values
    j,delta = choices[0]
    values[j] -= delta
    assert syndrome(h,values) == (0,0,0)
    return ("CORRECTED" if delta else "PASS"), values


def fixture(name, m, k=4):
    w = [[0 if name == "Z" else ((71*i+13*j+3*i*j)%256)-128 if name == "D"
          else (127 if (i+j)%2 else -128) for j in range(k)] for i in range(m)]
    x = {"Z":[1,1,1,1],"D":[1,-2,3,-4],"X":[-128,127,-128,127]}[name]
    return w,x


def wrap(value, bits=64):
    value %= 1 << bits
    return value-(1 << bits) if value >= 1 << (bits-1) else value


def fault_dot(row,x,mode):
    def force(v):
        if mode < 2:
            return wrap(v)
        bit = 0 if mode < 4 else 63
        raw = v % (1 << 64)
        raw = raw | (1 << bit) if mode % 2 else raw & ~(1 << bit)
        return wrap(raw)
    value = force(0)
    for a,b in zip(row,x):
        product = 0 if mode == 0 else -a*b if mode == 1 else a*b
        value = force(value+product)
    return value


@lru_cache(None)
def base_groups(code,layout,name):
    full = 29 if layout == "R29" else 32
    w,x = fixture(name,65)
    result = []
    for group,start in enumerate(range(0,65,full)):
        g = min(full,65-start)
        h = columns(code,g,full)
        a = [tuple(row) for row in w[start:start+g]]
        a += [tuple(sum(h[i][t]*a[i][k] for i in range(g)) for k in range(4)) for t in range(3)]
        owners = list(range(g)) + [32+(3*group+t)%8 if layout == "Pool32" else full+t for t in range(3)]
        expected = [sum(v*b for v,b in zip(row,x)) for row in a]
        result.append((h,a,owners,expected))
    return result


def physical_case(code,layout,name,bad,mode,policy):
    x = fixture(name,1)[1]
    all_received,all_published = [],[]
    products = 0
    corrected = False
    for h,a,original_owners,expected in base_groups(code,layout,name):
        owners = original_owners[:]
        retire = (0 if bad < 0 else bad) if policy != "SEC" else None
        erased = None
        if retire in owners:
            j = owners.index(retire)
            if policy == "SPARE":
                spare = next(k for k in range(40) if k != retire and k not in owners)
                owners[j] = spare
            else:
                if policy.startswith("CHECK"):
                    target = len(a)-3+int(policy[-1])
                    owners[j],owners[target] = owners[target],owners[j]
                    j = target
                erased = j
        received = expected[:]
        for j,row in enumerate(a):
            if j == erased:
                received[j] = 0
                continue
            products += 4
            if owners[j] == bad:
                received[j] = fault_dot(row,x,mode)
            assert policy == "SEC" or owners[j] != retire
        status,published = decode(h,received,erased)
        assert status != "DUE" and published == expected
        corrected |= status == "CORRECTED"
        all_received += received
        all_published += published
    return ("CORRECTED" if corrected else "PASS"),all_received,all_published,products


# Independent field implementation: logarithm/antilogarithm tables rather than
# the engine's shift/reduce multiplier and repeated-power inverse.
EXP = [1]*510
LOG = [0]*256
for _i in range(1,255):
    _v = EXP[_i-1] << 1
    EXP[_i] = _v ^ 0x11d if _v & 256 else _v
for _i in range(255):
    LOG[EXP[_i]] = _i
for _i in range(255,510):
    EXP[_i] = EXP[_i-255]
MUL = tuple(tuple(0 if not a or not b else EXP[LOG[a]+LOG[b]] for b in range(256)) for a in range(256))


def inverse(a):
    if not a:
        raise ValueError("zero inverse")
    return EXP[255-LOG[a]]


@lru_cache(None)
def field_columns(b):
    return tuple([(inverse(0^(i+3)),inverse(1^(i+3)),inverse(2^(i+3))) for i in range(b)]
                 + [(1,0,0),(0,1,0),(0,0,1)])


def field_syndrome(h,w):
    rank = len(h[0])
    s = [[0]*rank for _ in w[0]]
    for c,word in zip(h,w):
        for a in range(rank):
            table = MUL[c[a]]
            for b,value in enumerate(word):
                s[b][a] ^= table[value]
    return s


def field_decode(h,w,erased=None):
    w = [bytearray(x) for x in w]
    s = field_syndrome(h,w)
    informative = next((t for t in s if any(t)),None)
    if informative is None:
        return "PASS",w
    if erased is None:
        pivot = next(a for a,v in enumerate(informative) if v)
        normal = tuple(MUL[v][inverse(informative[pivot])] for v in informative)
        candidates = []
        for j,c in enumerate(h):
            if c[pivot] and tuple(MUL[v][inverse(c[pivot])] for v in c) == normal:
                candidates.append(j)
        if len(candidates) != 1:
            return "DUE",w
        j = candidates[0]
    else:
        j = erased
    pivot = next(a for a,v in enumerate(h[j]) if v)
    deltas = [MUL[t[pivot]][inverse(h[j][pivot])] for t in s]
    if any(tuple(MUL[c][delta] for c in h[j]) != tuple(t) for t,delta in zip(s,deltas)):
        return "DUE",w
    for b,delta in enumerate(deltas):
        w[j][b] ^= delta
    assert not any(any(t) for t in field_syndrome(h,w))
    return "CORRECTED",w


def field_encode(h,data):
    result = [bytearray(w) for w in data]
    for a in range(3):
        parity = bytearray(len(data[0]))
        for c,word in zip(h,data):
            for b,value in enumerate(word):
                parity[b] ^= MUL[c[a]][value]
        result.append(parity)
    return result


def frozen_object(name,width):
    if name == "O":
        words = [bytearray((17*i+19*b+7)%256 for b in range(width)) for i in range(32)]
        words[0][:4] = bytes([0,0,160,63])
        return words
    h = columns("C",29)
    w = [[(13*i+7*k)%17-8 for k in range(2)] for i in range(29)]
    values = [row[0]-2*row[1] for row in w]
    values += [sum(h[i][a]*values[i] for i in range(29)) for a in range(3)]
    return [bytearray(v.to_bytes(width,"little",signed=True)) for v in values]


def pattern(which,width):
    prefixes = [bytes([1]),bytes([0,2]),bytes([3,4]),bytes([255,0,1,128])]
    return prefixes[which].ljust(width,b"\0")


def alter(words,j,error):
    words[j] = bytearray(a^b for a,b in zip(words[j],error))


def raw_fingerprint(raw):
    labels = [8*b+k+1 for b,value in enumerate(raw) for k in range(8) if value & (1 << k)]
    index = 0
    for label in labels:
        index ^= label
    return len(labels)%2,index


def raw_repair_capture(received,reference):
    """Independent binary authority used only by validation/tests."""
    now = raw_fingerprint(received)
    d,s = now[0]^reference[0],now[1]^reference[1]
    if (d,s) == (0,0):
        return 0,bytearray(received)
    if d != 1 or not 1 <= s <= 8*len(received):
        return None,None
    result = bytearray(received)
    result[(s-1)//8] ^= 1 << ((s-1)%8)
    return s,result
