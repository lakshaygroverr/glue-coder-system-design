# Time 100 requests to the cached server, then compare the average with p50 / p95 / p99.
#   python server_cached.py   (other terminal)    then    python percentiles.py
import statistics, time
from urllib.request import urlopen

URL = "http://localhost:8000/feed"
times = []
for _ in range(100):
    start = time.perf_counter()
    urlopen(URL, timeout=30).read()
    times.append((time.perf_counter() - start) * 1000)
    time.sleep(0.1)  # spread over ~10 s so the 10-second cache runs out once along the way


def report(label, t):
    q = statistics.quantiles(t, n=100, method="inclusive")  # q[49] = p50, q[94] = p95, q[98] = p99
    print(f"{label:<22} avg {statistics.mean(t):5.0f} ms | p50 {q[49]:4.0f} | p95 {q[94]:4.0f} | p99 {q[98]:4.0f}")


report("100 requests:", times)
report("+ ONE 5 s timeout:", times + [5000.0])  # what if one user hit EP1's 5-second timeout?
