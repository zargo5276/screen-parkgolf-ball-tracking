import cv2
import numpy as np

def detect_ball(blur):
    circles = cv2.HoughCircles(
        blur,
        cv2.HOUGH_GRADIENT,
        dp=1.0,
        minDist=50,
        param1=100,
        param2=10,
        minRadius=10,
        maxRadius=35
    )
    if circles is not None:
        circles = np.uint16(np.around(circles))
        x, y, _ = circles[0][0]
        return (int(x), int(y))
    return None
