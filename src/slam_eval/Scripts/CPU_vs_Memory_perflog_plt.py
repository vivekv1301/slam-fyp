import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

def parse_pidstat_log(log_file):
    cpu_rows = []
    mem_rows = []

    with open(log_file, "r") as f:
        lines = f.readlines()

    i = 0
    while i < len(lines) - 1:
        line = lines[i].strip()

        # ---------- CPU HEADER ----------
        if "%CPU" in line and "Command" in line:
            header = line.split()
            data = lines[i + 1].split()

            try:
                time = datetime.strptime(data[0], "%H:%M:%S")
                cpu_idx = header.index("%CPU")
                cpu = float(data[cpu_idx])
                cpu_rows.append({"time": time, "cpu": cpu})
            except Exception:
                pass

            i += 2
            continue

        # ---------- MEMORY HEADER ----------
        if "RSS" in line and "%MEM" in line:
            header = line.split()
            data = lines[i + 1].split()

            try:
                time = datetime.strptime(data[0], "%H:%M:%S")
                rss_idx = header.index("RSS")
                rss_kb = float(data[rss_idx])
                mem_rows.append({"time": time, "mem": rss_kb / 1024})
            except Exception:
                pass

            i += 2
            continue

        i += 1

    cpu_df = pd.DataFrame(cpu_rows)
    mem_df = pd.DataFrame(mem_rows)

    if cpu_df.empty or mem_df.empty:
        raise RuntimeError("Failed to parse pidstat log — format mismatch")

    # Align CPU and memory by timestamp
    df = pd.merge_asof(
        cpu_df.sort_values("time"),
        mem_df.sort_values("time"),
        on="time",
        direction="nearest"
    )

    return df


# ================== PLOT WITH AVG & PEAK ==================

def plot_metrics(log_file, title):
    df = parse_pidstat_log(log_file)

    # ---- Time axis ----
    df["t"] = (df["time"] - df["time"].iloc[0]).dt.total_seconds()

    # ---- Statistics ----
    cpu_avg = df["cpu"].mean()
    cpu_peak = df["cpu"].max()

    mem_avg = df["mem"].mean()
    mem_peak = df["mem"].max()

    # ---- Figure ----
    fig, (ax1, ax2) = plt.subplots(
        2, 1,
        figsize=(10, 5),
        sharex=True
    )

    # ================= CPU =================
    ax1.plot(
        df["t"],
        df["cpu"],
        color="red",
        linewidth=1.3,
        alpha=1.0
    )

    # Thin solid peak marker (visual anchor)
    ax1.axhline(cpu_peak, color="red", linewidth=0.8, alpha=0.6)

    # Reference lines
    ax1.axhline(
        cpu_avg,
        color="black",
        linestyle="--",
        linewidth=2,
        label=f"Avg = {cpu_avg:.1f}%"
    )
    ax1.axhline(
        cpu_peak,
        color="darkred",
        linestyle=":",
        linewidth=2,
        label=f"Peak = {cpu_peak:.1f}%"
    )

    ax1.set_ylabel("CPU (%)")
    ax1.set_ylim(0, 180)
    ax1.set_title("CPU Usage")
    ax1.grid(True)
    ax1.legend()

    # ================= MEMORY =================
    ax2.step(
        df["t"],
        df["mem"],
        where="post",
        color="blue",
        linewidth=1.4
    )

    # Thin solid peak marker
    ax2.axhline(mem_peak, color="blue", linewidth=0.8, alpha=0.6)

    # Reference lines
    ax2.axhline(
        mem_avg,
        color="black",
        linestyle="--",
        linewidth=2,
        label=f"Avg = {mem_avg:.1f} MB"
    )
    ax2.axhline(
        mem_peak,
        color="navy",
        linestyle=":",
        linewidth=2,
        label=f"Peak = {mem_peak:.1f} MB"
    )

    ax2.set_ylabel("Memory (MB)")
    ax2.set_xlabel("time (s)")
    ax2.set_title("Memory Usage")
    ax2.grid(True)
    ax2.legend()

    # ================= TITLE & LAYOUT =================
    fig.suptitle(title, fontsize=14, y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.96])

    plt.show()


# ================== RUN ==================

plot_metrics("gmapping_perf.log", "GMapping Performance Metrics")
plot_metrics("karto_perf.log", "Karto SLAM Performance Metrics")

