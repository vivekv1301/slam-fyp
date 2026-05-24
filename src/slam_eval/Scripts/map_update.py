#!/usr/bin/env python3

import rospy
import numpy as np
from nav_msgs.msg import OccupancyGrid

class MapUpdateRate:
    def __init__(self):
        self.prev_map = None
        self.prev_time = None

        self.update_count = 0
        self.total_time = 0.0
        self.changed_cells = []

        # % of cells that must change to count as an update
        self.change_threshold = 0.01  # 1%

        rospy.Subscriber("/map", OccupancyGrid, self.map_callback, queue_size=1)
        rospy.loginfo("Map update rate node started")

    def map_callback(self, msg):
        current_time = msg.header.stamp.to_sec()

        # Convert map to NumPy
        current_map = np.array(msg.data, dtype=np.int8)

        # First map received
        if self.prev_map is None:
            self.prev_map = current_map
            self.prev_time = current_time
            return

        # Compute time difference
        dt = current_time - self.prev_time
        if dt <= 0:
            return

        # Handle map size change
        if current_map.shape != self.prev_map.shape:
            rospy.loginfo("Map size changed — treating as full update")
            diff_cells = current_map.size
        else:
            diff_cells = np.sum(current_map != self.prev_map)

        change_ratio = diff_cells / float(current_map.size)

        # Count only meaningful updates
        if change_ratio >= self.change_threshold:
            self.update_count += 1
            self.total_time += dt
            self.changed_cells.append(diff_cells)

        self.prev_map = current_map
        self.prev_time = current_time

    def shutdown(self):
        print("\n===== MAP UPDATE RATE RESULTS =====")
        if self.total_time > 0 and self.update_count > 0:
            rate = self.update_count / self.total_time
            print(f"Map updates detected : {self.update_count}")
            print(f"Elapsed map time     : {self.total_time:.2f} s")
            print(f"Map update rate      : {rate:.3f} Hz")
            print(f"Avg cells changed    : {np.mean(self.changed_cells):.1f}")
        else:
            print("Not enough map updates detected.")

if __name__ == "__main__":
    rospy.init_node("map_update_rate", anonymous=True)
    mur = MapUpdateRate()
    rospy.on_shutdown(mur.shutdown)
    rospy.spin()

