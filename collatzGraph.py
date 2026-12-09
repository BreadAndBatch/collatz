import threading
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import queue
import time
import os

# Initialize variables
x = int(0)  # Shared counter for assigning unique numbers
next_x_lock = threading.Lock()  # Lock to protect access to x
data_queue = queue.Queue()  # Thread-safe queue to share results
xs = []
zs = []

# Detect number of CPU threads
num_threads = os.cpu_count()

# Function for each worker thread to process a unique number
def collatz_worker(thread_id):
    global x
    while True:
        # Assign a unique number using a thread lock
        with next_x_lock:
            x += 1
            my_x = x  # Number in question

        y = my_x   # Number to work with
        z = 0      # Number that tracks how many iterations it takes to reach 1

        # Loop until number equals 1
        while y != 1:
            # If a number is odd, take x * 3 + 1
            if y % 2 != 0: # x is not even
                y = (y * 3) + 1
            # If a number is even, take x / 2
            else: # x is even
                y = y / 2
            # We want to know how many iterations it takes for the number to reach 1
            z += 1

        # Print result with thread info
        print(f"Thread-{thread_id}: x = {my_x}, z = {z}")

        # Put result in queue (number may arrive out of order)
        data_queue.put((my_x, z))

        # Optional tiny delay to avoid CPU overload
        time.sleep(0.001)

# Set up the figure and axes
fig, ax = plt.subplots()
line, = ax.plot([], [], lw=2)
ax.set_xlabel("Starting Number (x)")
ax.set_ylabel("Steps to Reach 1 (z)")
ax.set_title(f"Collatz Conjecture Visualization ({num_threads} threads)")

# Update function for animation
def update(frame):
    # Drain queue of available results
    while not data_queue.empty():
        x_val, z_val = data_queue.get()
        xs.append(x_val)
        zs.append(z_val)

    # Update plot data
    line.set_data(xs, zs)

    # Dynamically adjust axis limits
    ax.relim()
    ax.autoscale_view()

    return line,

# Launch worker threads with unique IDs
for thread_id in range(num_threads):
    threading.Thread(target=collatz_worker, args=(thread_id,), daemon=True).start()

# Set up the animation
ani = animation.FuncAnimation(fig, update, interval=100)

# Show the plot window
plt.show()
