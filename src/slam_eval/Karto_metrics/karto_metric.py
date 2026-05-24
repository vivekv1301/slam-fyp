import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import math
import rosbag
from PIL import Image
from collections import Counter

# === Map Metrics ===
def compute_map_metrics(pgm_path):
    img = Image.open(pgm_path)
    data = np.array(img)

    occupied = data[data < 205]
    total = data.size

    counts = Counter(occupied.flatten())
    entropy = -sum((c/len(occupied)) * math.log2(c/len(occupied)) for c in counts.values() if c > 0)

    x_range = data.shape[1]
    y_range = data.shape[0]

    print(f"Map Extent: X = {x_range}, Y = {y_range}")
    print(f"Map Entropy: {entropy:.2f}")
    print(f"Occupied Cell Ratio: {len(occupied)/total:.4f}")

# === Trajectory Metrics ===
def compute_trajectory_metrics(csv_path):
    df = pd.read_csv(csv_path)

    x_col = "field.pose.pose.position.x"
    y_col = "field.pose.pose.position.y"
    t_col = "%time"

    df['time_s'] = df[t_col] * 1e-9
    df['dx'] = df[x_col].diff()
    df['dy'] = df[y_col].diff()
    df['dt'] = df['time_s'].diff()

    df = df[df['dt'] > 0]

    df['velocity'] = np.sqrt(df['dx']**2 + df['dy']**2) / df['dt']
    df['acceleration'] = df['velocity'].diff() / df['dt']

    total_distance = np.sqrt(df['dx']**2 + df['dy']**2).sum()
    avg_smoothness = df['acceleration'].abs().mean()
    jumps = (np.sqrt(df['dx']**2 + df['dy']**2) > 1.0).sum()

    print(f"Trajectory Length: {total_distance:.2f} m")
    print(f"Trajectory Smoothness (avg accel): {avg_smoothness:.4f} m/s²")
    print(f"Pose Jumps Detected: {jumps}")

# === Performance Log Metrics ===
def parse_perf_log(log_path):
    times, cpu, mem = [], [], []
    with open(log_path) as f:
        for line in f:
            if "CPU" in line and "Memory" in line:
                parts = line.strip().split()
                try:
                    times.append(float(parts[0]))
                    cpu.append(float(parts[2].strip('%')))
                    mem.append(float(parts[4].strip('MB')))
                except:
                    continue

    if times:
        plt.plot(times, cpu, label='CPU Usage (%)')
        plt.plot(times, mem, label='Memory Usage (MB)')
        plt.xlabel('Time (s)')
        plt.legend()
        plt.title('Karto Performance Metrics')
        plt.savefig('karto_perf_plot.png')
        print("Saved performance plot as karto_perf_plot.png")
    else:
        print("No timing data found in performance log.")

# === Map Update Rate ===
def compute_map_update_rate(bag_path):
    bag = rosbag.Bag(bag_path)
    map_msgs = [t.to_sec() for _, _, t in bag.read_messages(topics=['/map'])]
    if len(map_msgs) < 2:
        print("Map Update Rate: 0.00 Hz (no updates found)")
    else:
        duration = map_msgs[-1] - map_msgs[0]
        rate = len(map_msgs) / duration
        print(f"Map Update Rate: {rate:.2f} Hz")
    bag.close()

# === Run All Metrics ===
if __name__ == "__main__":
    print("=== Karto Map Metrics ===")
    compute_map_metrics("karto_map.pgm")

    print("\n=== Karto Trajectory Metrics ===")
    compute_trajectory_metrics("karto_odom.csv")

    print("\n=== Karto Performance Log ===")
    parse_perf_log("karto_perf.log")

    print("\n=== Karto Map Update Rate ===")
    compute_map_update_rate("karto_traj.bag")
