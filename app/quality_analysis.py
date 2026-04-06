import cv2
import numpy as np

def get_blur_score(image):
    """
    Calculates a blur score using Laplacian variance with log scaling.
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
    # Log scaling provides a steadier score range across varied content
    return min(100, np.log1p(laplacian_var) * 20)

def get_brightness_score(image):
    """Calculates a brightness score."""
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    brightness = hsv[:, :, 2].mean()
    return min(100, brightness / 2.0)

def get_quality_score_and_reason(image):
    """Calculates an overall quality score and provides a more accurate reason."""
    blur_score = get_blur_score(image)
    brightness_score = get_brightness_score(image)
    
    total_score = (blur_score + brightness_score) / 2
    
    reason = ""
    # Adjusted blur threshold for reasoning
    if blur_score < 30:
        reason += "Image may be blurry. "
    else:
        reason += "Image is sharp. "

    if brightness_score < 40:
        reason += "Image may be too dark."
    elif brightness_score > 90:
        reason += "Image may be overexposed."
    else:
        reason += "Good lighting."
        
    return total_score, reason

def get_quality_score_for_video(frames):
    """Calculates an overall quality score for a video from its frames."""
    if not frames:
        return 0, "Could not process video frames."
    scores = [get_quality_score_and_reason(frame)[0] for frame in frames]
    avg_score = np.mean(scores)
    
    if avg_score > 60:
        reason = "Video has good clarity and lighting."
    else:
        reason = "Video may have blurry frames or poor lighting."
        
    return avg_score, reason
