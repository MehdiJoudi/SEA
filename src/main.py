
import argparse
import os
import time
import shutil
from multiprocessing import Process, Queue, Value, Semaphore
from src.processing.video_tasks import extract_frames, reassemble_video
from src.processing.worker import worker_process
from src.utils.config import load_config

def main():
    """
    Main function to coordinate the video processing pipeline.
    """
    parser = argparse.ArgumentParser(description="Parallel Video Processor")
    parser.add_argument('--config', type=str, default='config.json', help='Path to the configuration file.')
    parser.add_argument('--video', type=str, required=True, help='Path to the input video file.')
    args = parser.parse_args()

    config = load_config(args.config)
    num_processes = config.get('num_processes', 2)
    num_threads_per_process = config.get('num_threads_per_process', 2)
    filter_type = config.get('filter_type', 'grayscale')

    input_video_path = args.video
    if not os.path.exists(input_video_path):
        print(f"Error: Input video '{input_video_path}' not found.")
        return

    # --- Setup temporary directories ---
    temp_dir = "temp_frames"
    processed_dir = os.path.join(temp_dir, "processed")
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    os.makedirs(processed_dir)

    # --- 1. Extract Frames ---
    print("Step 1: Extracting frames from video...")
    start_time = time.time()
    frame_rate, total_frames, frame_paths = extract_frames(input_video_path, temp_dir)
    if total_frames == 0:
        print("Could not extract frames from video.")
        return
    print(f"Extracted {total_frames} frames in {time.time() - start_time:.2f} seconds.")

    # --- 2. Process Frames in Parallel ---
    print("\nStep 2: Processing frames in parallel...")
    task_queue = Queue()
    processed_files_counter = Value('i', 0)
    log_semaphore = Semaphore(1)

    for path in frame_paths:
        task_queue.put(path)

    processes = []
    processing_start_time = time.time()

    for i in range(num_processes):
        p = Process(target=worker_process, args=(
            i,
            task_queue,
            processed_files_counter,
            log_semaphore,
            num_threads_per_process,
            filter_type,
            processed_dir
        ))
        processes.append(p)
        p.start()
        task_queue.put('DONE')

    for p in processes:
        p.join()

    print(f"Processed {processed_files_counter.value} frames in {time.time() - processing_start_time:.2f} seconds.")

    # --- 3. Reassemble Video ---
    print("\nStep 3: Reassembling video from processed frames...")
    reassemble_start_time = time.time()
    output_video_name = f"processed_{os.path.basename(input_video_path)}"
    output_video_path = os.path.join("output_videos", output_video_name)
    
    reassemble_video(processed_dir, output_video_path, frame_rate)
    print(f"Reassembled video in {time.time() - reassemble_start_time:.2f} seconds.")
    print(f"Output video saved to: {output_video_path}")

    # --- Cleanup ---
    shutil.rmtree(temp_dir)
    print("\nCleanup complete. Temporary files removed.")
    print(f"\nTotal execution time: {time.time() - start_time:.2f} seconds.")

if __name__ == "__main__":
    main()
