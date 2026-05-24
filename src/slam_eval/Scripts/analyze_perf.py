def analyze_log(filename, process_keyword="slam", label="Algorithm"):
    cpu_values = []
    mem_values = []

    cpu_idx = None
    rss_idx = None
    mode = None   # "cpu" or "mem"

    with open(filename, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            parts = line.split()

            # ---------- Detect CPU header ----------
            if "%CPU" in parts and "Command" in parts:
                cpu_idx = parts.index("%CPU")
                mode = "cpu"
                continue

            # ---------- Detect MEMORY header ----------
            if "RSS" in parts and "%MEM" in parts:
                rss_idx = parts.index("RSS")
                mode = "mem"
                continue

            # ---------- Data lines ----------
            if process_keyword in line:
                try:
                    if mode == "cpu" and cpu_idx is not None:
                        cpu = float(parts[cpu_idx])
                        cpu_values.append(cpu)

                    elif mode == "mem" and rss_idx is not None:
                        rss_mb = float(parts[rss_idx]) / 1024.0  # KB → MB
                        mem_values.append(rss_mb)

                except Exception:
                    continue

    # ---------- Metrics ----------
    avg_cpu = sum(cpu_values) / len(cpu_values) if cpu_values else 0
    peak_cpu = max(cpu_values) if cpu_values else 0

    avg_mem = sum(mem_values) / len(mem_values) if mem_values else 0
    peak_mem = max(mem_values) if mem_values else 0

    print(f"\n=== {label} Computational Profile ===")
    print(f"Average CPU Usage: {avg_cpu:.2f}%")
    print(f"Peak CPU Usage: {peak_cpu:.2f}%")
    print(f"Average Memory Usage (RSS): {avg_mem:.2f} MB")
    print(f"Peak Memory Usage (RSS): {peak_mem:.2f} MB")


if __name__ == "__main__":
    analyze_log("karto_perf.log", process_keyword="karto", label="Karto SLAM")
    analyze_log("gmapping_perf.log", process_keyword="gmapping", label="GMapping SLAM")

