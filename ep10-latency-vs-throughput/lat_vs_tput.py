# Send N requests one at a time, then W at once. Print latency and requests per second.
#   python lat_vs_tput.py 20 10
import statistics, sys, time
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen

URL = "http://localhost:8000/feed"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
W = int(sys.argv[2]) if len(sys.argv) > 2 else 10


def one(_):
    start = time.perf_counter()
    urlopen(URL, timeout=30).read()
    return (time.perf_counter() - start) * 1000  # milliseconds


for label, workers in [("one at a time", 1), (f"{W} at once", W)]:
    start = time.perf_counter()
    with ThreadPoolExecutor(workers) as pool:
        times = list(pool.map(one, range(N)))
    total = time.perf_counter() - start
    print(f"{label:>14}: latency {statistics.median(times):5.0f} ms | "
          f"throughput {N / total:4.1f} requests/s")
