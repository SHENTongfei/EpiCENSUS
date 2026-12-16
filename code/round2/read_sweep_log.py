import io
p = r"c:\Users\TS\WorkBuddy\2026-12-09-01-31-23\_recompute\calib_sweep_log.txt"
raw = open(p, "rb").read()
for enc in ("utf-16", "utf-8", "latin-1"):
    try:
        txt = raw.decode(enc)
        break
    except Exception:
        pass
lines = [x for x in txt.splitlines() if x.strip()]
print("LINES", len(lines))
for x in lines[-15:]:
    print(x)
