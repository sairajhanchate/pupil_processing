# import matplotlib.pyplot as plt

# # Example: Data collected during your loop
# frame_numbers = [1, 2, 3, 4, 5]
# pupil_sizes = [12, 14, 13, 15, 14]

# plt.figure(figsize=(8, 4))
# plt.plot(frame_numbers, pupil_sizes, marker='o', linestyle='-', color='b')

# plt.title("Pupil Size over Frames")
# plt.xlabel("Frame Number")
# plt.ylabel("Size (pixels)")
# plt.grid(True)

# plt.show() #

import base64
import io
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator


def render_graph_b64(timestamps,sizes,title="Pupil Dynamics"):
    if not timestamps or not sizes: return None
    try:
        # Dark theme for matplotlib to match the UI
        plt.style.use('dark_background')
        fig=plt.figure(figsize=(6,4),dpi=150)
        ax=fig.add_subplot(111)
        ax.plot(timestamps,sizes, color='#0D6EFD', linewidth=2)
        ax.set_xlabel("Time (s)", color='#E0E0E0')
        ax.set_ylabel("Pupil Size (mm)", color='#E0E0E0')
        ax.set_title(title, color='#FFFFFF', fontweight='bold')
        ax.grid(True, color='#333333', linestyle='--', alpha=0.5)
        # Remove top and right spines
        ax.spines['left'].set_position('zero')
        ax.spines['bottom'].set_position('zero')

        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['bottom'].set_color('#555555')
        ax.spines['left'].set_color('#555555')
        ax.autoscale(enable=True, axis='y', tight=False)
        fig.tight_layout()
        buf=io.BytesIO()
        fig.savefig(buf,format="png", facecolor='#0B0F19', edgecolor='none')
        plt.close(fig)
        buf.seek(0)
        return "data:image/png;base64,"+base64.b64encode(buf.read()).decode()
    except Exception as e:
        print("render_graph_b64 failed:",e)
        return None
    

def showpupilgraph(pupil_sizes):
   
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(pupil_sizes, color='green', linewidth=2, marker='o', markersize=2)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))

    # Formatting
    ax.set_title("Pupil Data Over Time")
    ax.set_xlabel("Frame Number")
    ax.set_ylabel("Pupil Size")
    ax.grid(True, linestyle='--', alpha=0.7)

    plt.show()
# # Example data collected from your 6000ms recording
# # Let's say you recorded frame numbers or seconds
# x_data = [1, 2, 3, 4, 5, 6] 
# y_data = [12, 15, 14, 13, 16, 15] # Example pupil sizes
# def
# fig, ax = plt.subplots(figsize=(8, 4))

# # Plot the data
# ax.plot( y_data, color='green', linewidth=2, marker='o')

# # --- THE FIX FOR WHOLE NUMBERS ---
# # This forces the x-axis to only use integer (whole number) ticks
# ax.xaxis.set_major_locator(MaxNLocator(integer=True))

# # Formatting
# ax.set_title("Pupil Data Over Time")
# ax.set_xlabel("Time (Seconds) or Frame Number")
# ax.set_ylabel("Pupil Coordinate / Size")
# ax.grid(True, linestyle='--', alpha=0.7)

# plt.show()