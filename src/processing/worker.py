
import os
from concurrent.futures import ThreadPoolExecutor
from src.processing.filters import apply_filter

def image_processing_task(frame_path, processed_dir, filter_type):
    """
    Task to apply a filter to a single image frame.
    """
    try:
        base_name = os.path.basename(frame_path)
        output_path = os.path.join(processed_dir, base_name)
        apply_filter(frame_path, output_path, filter_type)
        return True, frame_path
    except Exception as e:
        return False, str(e)

def worker_process(process_id, task_queue, processed_counter, log_semaphore, num_threads, filter_type, processed_dir):
    """
    A worker process that consumes image paths from the task queue and processes them.
    """
    with log_semaphore:
        print(f"[Process {process_id}] Started with {num_threads} threads for filter '{filter_type}'.")

    with ThreadPoolExecutor(max_workers=num_threads) as executor:
        future_to_path = {}
        while True:
            frame_path = task_queue.get()
            if frame_path == 'DONE':
                break

            future = executor.submit(image_processing_task, frame_path, processed_dir, filter_type)
            future_to_path[future] = frame_path

        for future in future_to_path:
            path = future_to_path[future]
            try:
                success, result = future.result()
                if success:
                    with processed_counter.get_lock():
                        processed_counter.value += 1
                else:
                    with log_semaphore:
                        print(f"[Process {process_id}] Error processing {path}: {result}")
            except Exception as e:
                with log_semaphore:
                    print(f"[Process {process_id}] Critical error with future for {path}: {e}")

    with log_semaphore:
        print(f"[Process {process_id}] Finished processing tasks.")
