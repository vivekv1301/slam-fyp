#!/usr/bin/env python3
import sys
import pandas as pd
import numpy as np

def compute_metrics(csv_file):
    # Load odometry CSV
    df = pd.read_csv(csv_file)

    # Try to detect columns for x, y, and timestamp
    # Adjust these names depending on your CSV structure
    if 'field.pose.pose.position.x' in df.columns:
        x = df['field.pose.pose.position.x']
        y = df['field.pose.pose.position.y']
    elif 'x' in df.columns and 'y' in df.columns:
        x = df['x']
        y = df['y']
    else:
        raise ValueError("Could not find x/y columns in CSV")

    # Timestamp column
    if '%time' in df.columns:
        t = df['%time']
    elif 'time' in df.columns:
        t = df['time']
    else:
        raise ValueError("Could not find timestamp column in CSV")

    # --- Map completeness (extent of explored area) ---
    x_range = x.max() - x.min()
    y_range = y.max() - y.min()
    explored_area_extent = (x_range, y_range)

    # --- Trajectory RMSE (vs origin as simple baseline if no ground truth) ---
    # If you have ground truth, replace with df_gt values
    rmse = np.sqrt(np.mean((x - x.mean())**2 + (y - y.mean())**2))

    # --- Map update rate ---
    # Convert timestamps to seconds if needed
    deltas = pd.Series(t).diff().dropna()
    deltas = deltas[deltas > 0]  # filter out non-positive diffs
    update_rate = 1.0 / deltas.mean() if len(deltas) > 0 else 0

    # Print results
    print(f"\n=== Metrics for {csv_file} ===")
    print(f"Map Completeness (extent): X range = {x_range:.2f}, Y range = {y_range:.2f}")
    print(f"Trajectory RMSE (approx): {rmse:.2f} m")
    print(f"Map Update Rate: {update_rate:.2f} Hz")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 map_metrics.py <odom.csv>")
        sys.exit(1)

    csv_file = sys.argv[1]
    compute_metrics(csv_file)
