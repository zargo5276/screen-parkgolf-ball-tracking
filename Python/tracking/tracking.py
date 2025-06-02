import cv2
import numpy as np
import os
import logging
import time
from collections import deque

from tracker.calibration import load_calibration, load_roi_and_perspective
from tracker.utils import (
    calc_distance,
    get_average_center,
    calc_angle_deg,
    get_direction_text,
    to_grayscale,
    load_camera_settings
)
from tracker.vision import (
    detect_ball_by_shape,
    detect_ball,
    get_hsv_range
)

def tracking():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    roi, perspective_matrix = load_roi_and_perspective(base_dir)
    camera_matrix, dist_coeffs = load_calibration(base_dir)

    # ✅ 연결된 카메라 번호와 해상도 불러오기
    cam_index, width, height = load_camera_settings()
    cap = cv2.VideoCapture(cam_index)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    start_time = time.time()
    frame_counter = 0
    avg_fps = 0
    hsv_range = None
    use_shape_detect = True

    ready_duration_sec = 1.0
    ready_tolerance = 10
    shot_threshold = 30
    frame_tolerance = int(fps * ready_duration_sec)

    recent_positions = deque(maxlen=frame_tolerance)
    state = "None"
    ready_center = None
    shot_center = None
    frame_count = 0
    ready_frame = 0
    shot_frame = 0
    result_log = []
    ball_center = None
    not_found_count = 0
    performance_times = []

    log_dir = os.path.join(base_dir, 'log')
    log_file = os.path.join(log_dir, 'result.txt')
    os.makedirs(log_dir, exist_ok=True)

    logging.basicConfig(filename=log_file, level=logging.INFO,
                        format='%(message)s', encoding='utf-8')
    logging.info(f"\n\n=== Program started at {time.strftime('%Y-%m-%d %H:%M:%S')} ===")

    result_speed = None
    result_direction = None
    ball_state = None

    while True:
        frame_start = time.perf_counter()
        ret, frame = cap.read()
        if not ret:
            break

        undistorted = cv2.undistort(frame, camera_matrix, dist_coeffs)
        warped = cv2.warpPerspective(undistorted, perspective_matrix, (roi[2], roi[3]))
        frame_count += 1

        frame_counter += 1
        elapsed = time.time() - start_time
        if elapsed >= 1.0:
            avg_fps = frame_counter / elapsed
            frame_counter = 0
            start_time = time.time()

        gray = to_grayscale(warped)

        if use_shape_detect:
            ball_center = detect_ball_by_shape(gray)
        else:
            ball_center = detect_ball(warped, hsv_range)

        frame_end = time.perf_counter()
        frame_time = frame_end - frame_start
        performance_times.append(frame_time)

        if ball_center is not None:
            recent_positions.append(ball_center)

            if len(recent_positions) == frame_tolerance:
                avg_center = get_average_center(recent_positions)
                deviations = [calc_distance(p, avg_center) for p in recent_positions]
                avg_deviation = sum(deviations) / len(deviations)

                if state == "None" and avg_deviation < ready_tolerance:
                    state = "Ready"
                    ready_center = avg_center
                    ready_frame = frame_count
                    logging.info(f"Ready 상태 진입: {ready_center} (Frame: {ready_frame})")
                    hsv_range = get_hsv_range(warped, ball_center)
                    use_shape_detect = False
                    ball_state = 0

                elif state == "Ready":
                    distance = calc_distance(ball_center, ready_center)
                    if distance > shot_threshold:
                        state = "Shot"
                        shot_frame = frame_count
                        logging.info(f"Shot 상태 진입: {ball_center} (Frame: {shot_frame})")
                        ball_state = 1
        else:
            not_found_count += 1
            if state == "Shot" and not_found_count >= 3:
                state = "Shot2"
                if recent_positions:
                    shot_center = recent_positions[-1]
                logging.info(f"Shot2 상태 진입: {shot_center} (Frame: {shot_frame})")

        if state == "Shot2" and ready_center and shot_center:
            distance_px = calc_distance(ready_center, shot_center)
            frame_diff = shot_frame - ready_frame
            time_sec = frame_diff / fps if fps > 0 else 0
            speed = distance_px / time_sec if time_sec > 0 else 0
            angle = calc_angle_deg(ready_center, shot_center)
            direction = get_direction_text(angle)
            avg_perf = sum(performance_times) / len(performance_times)

            result_speed = speed
            result_direction = direction
            logging.info(f"Average performance: {avg_perf:.4f} sec")
            logging.info(f"Average FPS: {avg_fps:.2f}")
            break

    cap.release()
    cv2.destroyAllWindows()

    return result_speed, result_direction, ball_state

if __name__ == "__main__":
    speed, direction, ball_state = tracking()
    # 추후 필요한 경우 이 값을 외부에서 사용 가능
