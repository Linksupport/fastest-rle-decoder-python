import os

SINGLE = [bytes([i]) for i in range(256)]


def main():
    path = os.environ.get("MAKEFUN_INPUT")
    if path is None:
        entries = os.listdir("/input")
        path = "/input/" + next(e for e in entries if e.endswith(".in"))
    out = os.environ.get("MAKEFUN_OUTPUT")
    if out is None:
        out = "/output/" + path.rsplit("/", 1)[1][:-3] + ".out"

    data = open(path, "rb").read()
    if data.endswith(b"\n"):
        data = data[:-1]

    parts = []
    letter = 0
    n = 0
    started = False
    for b in data:
        if b >= 97:
            if started:
                parts.append(SINGLE[letter] * n)
                n = 0
                started = False
            letter = b
        else:
            n = n * 10 + b - 48
            started = True
    if started:
        parts.append(SINGLE[letter] * n)

    with open(out, "wb") as f:
        f.write(b"".join(parts))
        f.write(b"\n")


main()
