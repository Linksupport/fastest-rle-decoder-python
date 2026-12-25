import os
import random
import string
import subprocess
import tempfile
import time


def naive(data):
    parts = []
    i = 0
    n = len(data)
    while i < n:
        c = data[i]
        j = i + 1
        while j < n and data[j] not in b"abcdefghijklmnopqrstuvwxyz":
            j += 1
        parts.append(chr(c).encode() * int(data[i + 1:j]))
        i = j
    return b"".join(parts) + b"\n"


def run_main(data):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".in") as fi:
        fi.write(data)
        inp = fi.name
    outp = inp + ".out"
    env = dict(os.environ)
    env["MAKEFUN_INPUT"] = inp
    env["MAKEFUN_OUTPUT"] = outp
    subprocess.run(["python3", "-P", "-s", "main.py"], env=env, check=True)
    with open(outp, "rb") as f:
        got = f.read()
    os.unlink(inp)
    os.unlink(outp)
    return got


def gen(seed):
    r = random.Random(seed)
    n = r.randint(1, 100)
    out = []
    for _ in range(n):
        c = r.choice(string.ascii_lowercase)
        cnt = r.choice([1, 1, 2, 10, r.randint(1, 1000000)])
        out.append((c.encode(), cnt))
    data = b"".join(c + str(cnt).encode() for c, cnt in out) + b"\n"
    return data


random.seed(0)
data = gen(0)
cases = [
    b"a1\n",
    b"a1000000\n",
    b"a2a3\n",
    b"a1b1c1\n",
    data,
]
for _ in range(50):
    cases.append(gen(random.randint(0, 10**9)))
for i, d in enumerate(cases):
    got = run_main(d)
    exp = naive(d)
    assert got == exp, (i, got[:50], exp[:50])
print("correctness OK:", len(cases), "cases")

big = b"".join(
    bytes([97 + (k % 26)]) + str(1000000 if k == 0 else 1).encode()
    for k in range(100000)
) + b"\n"
print("big case: pairs=%d decoded_len=%d" % (100000, 999999 + 1000000))


def timeit():
    best = None
    for _ in range(5):
        t = time.perf_counter()
        run_main(big)
        dt = time.perf_counter() - t
        best = dt if best is None else min(best, dt)
    return best


print("best-of-5: %.4f s" % timeit())
