# tracking_shot.py
import cv2
import numpy as np
import os
import time

from tracker.calibration import load_calibration, load_roi_and_perspective
from tracker.utils import (
    calc_distance,
    calc_angle_deg,
    get_direction_text,
    to_grayscale,
    load_camera_settings
)
from tracker.vision import (
    detect_ball_by_shape,
    detect_ball
)

def tracking_shot(ready_center, ready_frame, hsv_range, use_shape_detect=False):
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    roi, perspective_matrix = load_roi_and_perspective(base_dir)
    camera_matrix, dist_coeffs = load_calibration(base_dir)

    cam_index, width, height = load_camera_settings()
    cap = cv2.VideoCapture(cam_index)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    shot_threshold = 30
    not_found_count = 0
    performance_times = []

    frame_count = 0
    shot_center = None
    shot_frame = 0

    while True:
        frame_start = time.perf_counter()
        ret, frame = cap.read()
        if not ret:
            break

        undistorted = cv2.undistort(frame, camera_matrix, dist_coeffs)
        warped = cv2.warpPerspective(undistorted, perspective_matrix, (roi[2], roi[3]))
        frame_count += 1

        gray = to_grayscale(warped)
        ball_center = detect_ball_by_shape(gray) if use_shape_detect else detect_ball(warped, hsv_range)

        frame_end = time.perf_counter()
        frame_time = frame_end - frame_start
        performance_times.append(frame_time)

        if ball_center is not None:
            distance = calc_distance(ball_center, ready_center)
            if distance > shot_threshold:
                shot_center = ball_center
                shot_frame = frame_count
                break
        else:
            not_found_count += 1
            if not_found_count >= 3:
                break

    cap.release()
    cv2.destroyAllWindows()

    if ready_center and shot_center:
        distance_px = calc_distance(ready_center, shot_center)
        frame_diff = shot_frame - ready_frame
        time_sec = frame_diff / fps if fps > 0 else 0
        speed = distance_px / time_sec if time_sec > 0 else 0
        angle = calc_angle_deg(ready_center, shot_center)
        direction = get_direction_text(angle)
        return speed, direction, 1

    return None, None, -1
