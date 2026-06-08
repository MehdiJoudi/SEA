
import cv2
import os

def extract_frames(video_path, output_dir):
    """
    Extracts all frames from a video and saves them as images.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    vidcap = cv2.VideoCapture(video_path)
    frame_rate = vidcap.get(cv2.CAP_PROP_FPS)
    success, image = vidcap.read()
    count = 0
    frame_paths = []
    while success:
        frame_path = os.path.join(output_dir, f"frame_{count:06d}.jpg")
        cv2.imwrite(frame_path, image)
        frame_paths.append(frame_path)
        success, image = vidcap.read()
        count += 1
    return frame_rate, count, frame_paths

def reassemble_video(frames_dir, output_video_path, frame_rate):
    """
    Reassembles a video from a directory of frames.
    """
    frame_files = sorted([f for f in os.listdir(frames_dir) if f.endswith('.jpg')])
    if not frame_files:
        print("No frames to reassemble.")
        return

    # Get frame dimensions from the first frame
    first_frame = cv2.imread(os.path.join(frames_dir, frame_files[0]))
    height, width, layers = first_frame.shape

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    video = cv2.VideoWriter(output_video_path, fourcc, frame_rate, (width, height))

    for frame_file in frame_files:
        frame_path = os.path.join(frames_dir, frame_file)
        frame = cv2.imread(frame_path)
        if frame is None:
            continue
        if len(frame.shape) == 2:
            frame = cv2.cvtColor(frame, cv2.COLOR_GRAY2BGR)
        video.write(frame)

    video.release()
