import cv2
import numpy as np

def get_video_frames(video_path, max_frames=20):
    """Extracts frames from a video file."""
    cap = cv2.VideoCapture(video_path)
    frames = []
    count = 0
    while cap.isOpened() and count < max_frames:
        ret, frame = cap.read()
        if not ret:
            break
        frames.append(frame)
        count += 1
    cap.release()
    return frames

def resize_image(image, max_size=1024):
    """Resizes an image to a maximum size, preserving aspect ratio."""
    h, w, _ = image.shape
    if max(h, w) > max_size:
        ratio = max_size / max(h, w)
        new_h, new_w = int(h * ratio), int(w * ratio)
        return cv2.resize(image, (new_w, new_h))
    return image
