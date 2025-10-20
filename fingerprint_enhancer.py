import cv2
import numpy as np

def enhance_Fingerprint(img):
    # img expected as float-like grayscale image; convert to uint8
    try:
        arr = np.array(img, dtype=np.uint8)
    except Exception:
        arr = cv2.normalize(img, None, 0, 255, cv2.NORM_MINMAX).astype('uint8')
    # Apply CLAHE
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    enhanced = clahe.apply(arr)
    return enhanced
