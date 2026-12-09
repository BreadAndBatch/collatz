import numpy as np
import pyqtgraph as pg
from pyqtgraph.Qt import QtCore, QtWidgets
from numba import cuda
import threading
import queue
import os
import time
import sys

# Run from this x value to continue:
#record: x = 127456254, z = 950

# GPU kernel to compute Collatz steps for each number
@cuda.jit
def collatz_kernel(start_x, results):
    i = cuda.grid(1)
    if i < results.size:
        x = start_x + i
        y = x
        z = 0
        while y != 1:
            if y % 2:
                y = y * 3 + 1
            else:
                y = y // 2
            z += 1
        results[i] = z

# Thread-safe queue to share results from GPU to plotter
data_queue = queue.Queue()

# Parameters
# batch_size = 1024
batch_size = 65536
# start_x = 1
start_x = 127456254

# Worker thread to launch GPU jobs
def gpu_worker():
    global start_x
    while True:
        # Allocate output array
        result_host = np.zeros(batch_size, dtype=np.int32)
        result_device = cuda.to_device(result_host)

        # Launch GPU kernel
        # threads_per_block = 128   # Safe starting point...
        threads_per_block = 1024    # buuuuut the 4090 can do this...
        blocks = (batch_size + threads_per_block - 1) // threads_per_block
        collatz_kernel[blocks, threads_per_block](start_x, result_device)

        # Copy result back
        result_device.copy_to_host(result_host)

        # Enqueue results
        for i in range(batch_size):
            x_val = start_x + i
            z_val = int(result_host[i])
            data_queue.put((x_val, z_val))
            #print(f"GPU: x = {x_val}, z = {z_val}")

        start_x += batch_size
        time.sleep(0.001)  # Yield to CPU

# Plotting setup
xs, zs = [], []
window_size = 10000

# Track the highest z seen so far
highest_z = 0

# Qt Application and Plot
app = QtWidgets.QApplication(sys.argv)
win = pg.GraphicsLayoutWidget(title="Collatz Conjecture Visualization (GPU acceleration)")
win.resize(1000, 600)
plot = win.addPlot(title="Collatz Steps to Reach 1")
plot.setLabel('left', "Steps (z)")
plot.setLabel('bottom', "Starting Number (x)")
curve = plot.plot(pen='y')

# Update function using QTimer
def update_plot():
    global highest_z
    updated = False

    while not data_queue.empty():
        x_val, z_val = data_queue.get()

        # Check for a new record
        if z_val > highest_z:
            highest_z = z_val
            xs.append(x_val)
            zs.append(z_val)
            print(f"New record: x = {x_val}, z = {z_val}")
            updated = True

    if updated:
        curve.setData(xs, zs)


# Start GPU worker
threading.Thread(target=gpu_worker, daemon=True).start()

# Set up timer to refresh plot
timer = QtCore.QTimer()
timer.timeout.connect(update_plot)
timer.start(500)  # milliseconds

win.show()
sys.exit(app.exec())
