# tracking_ready.py
import cv2
import numpy as np
import os
from collections import deque

from tracker.calibration import load_calibration, load_roi_and_perspective
from tracker.utils import (
    calc_distance,
    get_average_center,
    to_grayscale,
    load_camera_settings
)
from tracker.vision import (
    detect_ball_by_shape,
    get_hsv_range
)

def tracking_ready():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    roi, perspective_matrix = load_roi_and_perspective(base_dir)
    camera_matrix, dist_coeffs = load_calibration(base_dir)

    cam_index, width, height = load_camera_settings()
    cap = cv2.VideoCapture(cam_index)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    ready_duration_sec = 1.0
    ready_tolerance = 10
    frame_tolerance = int(fps * ready_duration_sec)

    recent_positions = deque(maxlen=frame_tolerance)
    use_shape_detect = True

    hsv_range = None
    frame_count = 0
    ready_center = None
    ready_frame = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        undistorted = cv2.undistort(frame, camera_matrix, dist_coeffs)
        warped = cv2.warpPerspective(undistorted, perspective_matrix, (roi[2], roi[3]))
        frame_count += 1

        gray = to_grayscale(warped)
        ball_center = detect_ball_by_shape(gray) if use_shape_detect else None

        if ball_center is not None:
            recent_positions.append(ball_center)

            if len(recent_positions) == frame_tolerance:
                avg_center = get_average_center(recent_positions)
                deviations = [calc_distance(p, avg_center) for p in recent_positions]
                avg_deviation = sum(deviations) / len(deviations)

                if avg_deviation < ready_tolerance:
                    ready_center = avg_center
                    ready_frame = frame_count
                    hsv_range = get_hsv_range(warped, ball_center)
                    cap.release()
                    cv2.destroyAllWindows()
                    return ready_center, ready_frame, hsv_range, False, 0

    cap.release()
    cv2.destroyAllWindows()
    return None, None, None, None, -1
