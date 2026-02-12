import os
import time
import cv2
import platform
import numpy as np

import pupilfunctions
import pupilgraph
#import matplotlib
#matplotlib.use('TkAgg')  # Use an interactive backend compatible with Tkinter
#import matplotlib.pyplot as plt
#import threading
# Track any figures we show (so your Select button can close them)
#LAST_FIGS = []


# --- Main Video Processing Function ---
def process_video_and_analyze(video_source, data_queue, stop_event):
    """
    Captures video, detects the pupil, calculates its size,
    sends metrics back to the main process, and saves the raw video
    of the session to local storage.
    """
    is_recording = False
    cap = cv2.VideoCapture(video_source)
    if (video_source!=0):
         is_recording = True
    # Allow the camera sensor to warm up (fixes the "dark frame" issue)

    print("Initializing camera...")
    time.sleep(2.0)
    # 2. Define the exact target size
    width, height = 640, 480
    save_size = (width, height)

    
    # 3. Setup VideoWriter # Using 'XVID' for .avi or 'mp4v' for .mp4
    # === NEW: set up video writer to save the session ===

    cap.set(cv2.CAP_PROP_AUTO_WB, 0)
    if not cap.isOpened():
        print(f"Error: Cannot open video source {video_source}")
        return

    
    ts = int(cv2.getTickCount() / cv2.getTickFrequency())
    if platform.system() == "Windows":
        save_dir = "pupil_videos"
    else:
        save_dir = "/home/parag/pupil_videos"       # <— folder where videos are saved
    
    os.makedirs(save_dir, exist_ok=True)
    video_path1 = os.path.join(save_dir, f"{ts}_session.avi")
    video_path2 = os.path.join(save_dir, f"{ts}_session_pro.avi")

    fourcc = cv2.VideoWriter_fourcc(*'XVID')    # codec: XVID → .avi file
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 1.0:                               # fallback if FPS not reported
        fps = 60.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    out_raw = cv2.VideoWriter(video_path1, fourcc, fps, save_size)
    out_timer= cv2.VideoWriter(video_path2, fourcc, fps, save_size)
    print(f"[Video] Saving raw session video to {video_path1}")
    # === END video saving setup ===
    
    start_ticks = 0
    
    frame_count = 0
    if not out_raw.isOpened():
        print("Error: Could not open VideoWriter.")
        exit()
    if not out_timer.isOpened():
        print("Error: Could not open VideoWriter.")
        exit()

    focal_length_mm = 2.45
    sensor_width_mm = 3.6
    resolution_width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
    distance_mm = 50.8

    time_stamps = []
    pupil_sizes = []
    start_time = cv2.getTickCount()
    if (video_source!=0):
         start_ticks = time.perf_counter()
    while not stop_event.is_set():
        ret, frame = cap.read()
        if not ret:
            break
        
        # Flip the video upside down (180-degree rotation)
        frame = cv2.flip(frame, 1)      # use -1 for 180 degrees
         # 4. RESIZE FIX: Force the frame to match save_size exactly
        # This prevents the "0KB" or "corrupt file" error
        resized_frame = cv2.resize(frame, save_size, interpolation=cv2.INTER_AREA)
        # --- existing detection logic ---
        pupil_circle = pupilfunctions.detect_pupil_by_shape(frame)
        pupil_pixel_diameter = 0


        if pupil_circle:
            center, radius = pupil_circle
            
            cv2.circle(frame, center, radius, (0, 255, 0), 2)
            cv2.circle(frame, center, 1, (0, 0, 255), -1)
            cv2.rectangle(frame, (0, 0), (width-1, height-1), (0, 255, 0), 4)
            pupil_pixel_diameter = radius * 2

        display_frame = cv2.resize(frame, save_size, interpolation=cv2.INTER_AREA)
        if is_recording:
            #print("raw", radius)
            pupil_size_mm = pupilfunctions.calculate_pupil_size(
                pupil_pixel_diameter, distance_mm, sensor_width_mm, resolution_width, focal_length_mm)
            #print("pupilmm",pupil_size_mm)
            if pupil_size_mm > 0:
                current_time = (cv2.getTickCount() - start_time) / cv2.getTickFrequency()
                time_stamps.append(current_time)
                pupil_sizes.append(pupil_size_mm)
                #print("appended", pupil_sizes[-1])
                cv2.putText(display_frame, f"Pupil Size: {pupil_size_mm:.2f} mm", (10, 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 127), 2)
                
            elapsed_ms = (time.perf_counter() - start_ticks) * 1000
        
            if elapsed_ms >= 6000:
                is_recording = False
                out_raw.release()
                out_timer.release()
                #print("Recording finished.")
                stop_event.set()
                print("Elaspsed time:", elapsed_ms)
                break
            else:
            
                frame_count += 1
                cv2.putText(display_frame, f"Time: {int(elapsed_ms)}ms", (width-200, 20), 
                                cv2.FONT_HERSHEY_PLAIN, 1, (0, 255, 255), 2)
                cv2.putText(display_frame, f"Frame: {frame_count}", (15, height-20), 
                                cv2.FONT_HERSHEY_PLAIN, 1, (255, 255, 0), 2)
                out_timer.write(display_frame)
                 # 5. Write the resized frame to the file
                out_raw.write(resized_frame)
        # Show frame preview
        cv2.imshow("Pupil Detection", display_frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('s') and not is_recording:
            is_recording = True
            start_ticks = time.perf_counter()
            frame_count = 0
           # out_raw = cv2.VideoWriter('original.avi', fourcc, 20.0, save_size)
           # out_timer = cv2.VideoWriter('timer_with_border.avi', fourcc, 20.0, save_size)
           # print("Recording...")
        if key in [ord('q'), 27] or \
           cv2.getWindowProperty("Pupil Detection", cv2.WND_PROP_VISIBLE) < 1:
            stop_event.set()
            break

    # === NEW: clean up and close the saved video file ===
    cap.release()
    #out.release()
    if out_raw: out_raw.release()
    if out_timer: out_timer.release()
    print(f"[Video] Videos saved successfully: {video_path1}, {video_path2}")
    cv2.destroyAllWindows()
    # === END video saving ===

    # [THIS IS THE NEW CODE TO USE]

    # --- NEW processing & existing metrics logic ---
    if not pupil_sizes or not time_stamps:
        print("Could not extract any valid pupil data from the video.")
        data_queue.put(([], [], [])) # Send empty data
        return # Exit early

    print("Analyzing results... Filtering outliers and smoothing data.")
    
    # 1. Reject outliers (from PC code)
    #    !! IMPORTANT: You must copy the reject_and_interpolate_outliers function
    #    !! from your PC code into this RPi file for this line to work.
    time_stamps_proc, pupil_sizes_filtered = pupilfunctions.reject_and_interpolate_outliers(time_stamps, pupil_sizes, jump_frac=1)
    #time_stamps_proc=time_stamps
    #pupil_sizes_filtered=pupil_sizes
    # 2. Apply 5-point moving average (from PC code)
    # Check if there's still data left after filtering
    if not pupil_sizes_filtered:
        print("No valid data remaining after filtering outliers.")
        data_queue.put(([], [], []))
        return

    unsmoothed_sizes = np.convolve(pupil_sizes_filtered, np.ones(5) / 5, mode='valid').tolist()      #change to valid mode
    smoothed_sizes = [round(x, 4) for x in unsmoothed_sizes]
    del time_stamps_proc[:2]
    del time_stamps_proc[-2:]
    time_stamps_rounded = [round(x, 4) for x in time_stamps_proc]
    # Now, use the SMOOTHED data for metrics, queue, and saving
    metrics = pupilfunctions.analyze_pupil_metrics(time_stamps_proc, smoothed_sizes)
    m = pupilfunctions._compute_phase_metrics(time_stamps_proc, smoothed_sizes)
    
    table_rows = [
        ["Min Size (mm)",            f"{m['min_size']:.3f}"],
        ["Max Size (mm)",            f"{m['max_size']:.3f}"],
        ["Percentage Change (%)",    f"{m['pct_change']:.2f}"],
        ["Dilation Time (s)",        f"{m['dilation_time']:.3f}"],
        ["Contraction Time (s)",     f"{m['contraction_time']:.3f}"],
        ["Dilation Speed (mm/s)",    f"{m['dilation_speed']:.3f}"],
        ["Contraction Speed (mm/s)", f"{m['contraction_speed']:.3f}"],
    ]
    
    # IMPORTANT: Put the SMOOTHED data in the queue
    # Added video_path to the tuple

    #data_queue.put((time_stamps_proc, smoothed_sizes, table_rows, video_path))
    
    print("Video processing complete.")
    print("length", len(smoothed_sizes))
    print(smoothed_sizes)
    #print(time_stamps_rounded)
    print (m)
    pupilgraph.showpupilgraph(smoothed_sizes)
    # === Save data locally ===
    if platform.system() == "Windows":
        save_dir = "pupil_data"
    else:
        save_dir = "/home/parag/pupil_data"
    os.makedirs(save_dir, exist_ok=True)
    
    # Save the SMOOTHED array
    with open(os.path.join(save_dir, "pupil_sizes.txt"), "w") as f:
        for val in smoothed_sizes:
            f.write(f"{val}\n")
    
    # Save the length
    with open(os.path.join(save_dir, "pupil_sizes_length.txt"), "w") as f:
        f.write(str(len(smoothed_sizes)))
    
    print(f"[Saved] Pupil sizes saved to {save_dir}/pupil_sizes.txt")
    print(f"[Saved] Length saved to {save_dir}/pupil_sizes_length.txt")


if __name__ == '__main__':
    class DummyEvent:
        def is_set(self): return False
        def set(self): pass

    class DummyQueue:
        def put(self, data):
            print("Data put in dummy queue.")
            time_stamps, pupil_sizes, metrics = data
            if time_stamps:
                # Show separate Graph + Table windows in standalone mode
                pupilfunctions.plot_pupil_dynamics(
                    time_stamps, pupil_sizes, metrics,
                    save_path=None, eye='Left', show=True, return_fig=False
                )

    print("Running realtime.py in standalone test mode...")
    video_file_path = 'pupil_videos/adit_session.avi'
    #video_file_path=0   
    process_video_and_analyze(video_file_path, DummyQueue(), DummyEvent())
