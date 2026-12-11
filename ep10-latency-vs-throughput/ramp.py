# Re-run EP1's Locust test with more users each time; print throughput vs latency for each step.
#   python server.py 10   (other terminal)    then    python ramp.py
import csv, subprocess, sys

STEP = sys.argv[1] if len(sys.argv) > 1 else "20s"
for users in [10, 20, 40, 60, 80, 100]:
    subprocess.run([sys.executable, "-m", "locust", "-f", "locustfile.py", "--headless", "-u", str(users), "-r", "20",
                    "-t", STEP, "--host", "http://localhost:8000", "--csv", f"ramp_{users}", "--only-summary"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with open(f"ramp_{users}_stats.csv") as f:
        row = next(r for r in csv.DictReader(f) if r["Name"] == "Aggregated")
    print(f"{users:>3} users | throughput {float(row['Requests/s']):4.1f} req/s | latency p50 {row['50%']:>5} ms", flush=True)
