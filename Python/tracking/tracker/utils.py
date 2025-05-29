import numpy as np
import math

def to_grayscale(image):
    """
    기존 OpenCV 모듈의 GrayScale 수식식
    Gray = 0.299 * R + 0.587 * G + 0.114 * B
    """
    b, g, r = image[:, :, 0], image[:, :, 1], image[:, :, 2]
    gray = 0.114 * b + 0.587 * g + 0.299 * r
    return gray.astype(np.uint8)

def calc_distance(p1, p2):
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

def get_average_center(positions):
    xs, ys = zip(*positions)
    return (sum(xs) // len(xs), sum(ys) // len(ys))

def calc_angle_deg(p1, p2):
    dx = p2[0] - p1[0]
    dy = p1[1] - p2[1]
    angle_rad = math.atan2(dx, dy)
    return math.degrees(angle_rad)

def get_direction_text(angle):
    if -22.5 < angle <= 22.5:
        return "Left"
    elif 22.5 < angle <= 67.5:
        return "Forward-Left"
    elif 67.5 < angle <= 112.5:
        return "Forward"
    elif 112.5 < angle <= 157.5:
        return "Forward-Right"
    elif angle > 157.5 or angle <= -157.5:
        return "Right"
    elif -157.5 < angle <= -112.5:
        return "Backward-Right"
    elif -112.5 < angle <= -67.5:
        return "Backward"
    elif -67.5 < angle <= -22.5:
        return "Backward-Left"
    else:
        return "Unknown"
