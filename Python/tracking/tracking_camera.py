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
    # camera_matrix, dist_coeffs = load_calibration(base_dir)

    # 카메라 설정 불러오기
    cam_index, width, height = load_camera_settings()
    cap = cv2.VideoCapture(cam_index)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:  # 카메라에서 FPS 못 읽은 경우 기본값 지정
        fps = 30

    if not cap.isOpened():
        logging.error(f"[ERROR] 카메라 열기 실패: {cam_index}")
        return

    # 로그 파일 설정
    log_dir = os.path.join(base_dir, 'log')
    log_file = os.path.join(log_dir, 'result.txt')
    os.makedirs(log_dir, exist_ok=True)

    logging.basicConfig(filename=log_file, level=logging.INFO,
                        format='%(message)s', encoding='utf-8')
    logging.info(f"\n\n=== Program started at {time.strftime('%Y-%m-%d %H:%M:%S')} ===")

    # 변수 초기화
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
    last_combined = None

    while True:
        frame_start = time.perf_counter()
        ret, frame = cap.read()
        if not ret:
            logging.warning("[WARNING] 프레임을 읽지 못했습니다.")
            continue

        # undistorted = cv2.undistort(frame, camera_matrix, dist_coeffs)
        warped = cv2.warpPerspective(frame, perspective_matrix, (roi[2], roi[3]))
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
            not_found_count = 0
            logging.info(f"[Frame {frame_count}] 현재 공 중심좌표: {ball_center}, 프레임 처리 시간: {frame_time:.4f} sec")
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

                elif state == "Ready":
                    distance = calc_distance(ball_center, ready_center)
                    if distance > shot_threshold:
                        state = "Shot"
                        shot_frame = frame_count
                        logging.info(f"Shot 상태 진입 (Frame: {shot_frame})")
        else:
            not_found_count += 1
            logging.info(f"[Frame {frame_count}] 공 미탐지, 프레임 처리 시간: {frame_time:.4f} sec")
            if state == "Shot" and not_found_count >= 3:
                state = "Shot2"
                if recent_positions:
                    shot_center = recent_positions[-1]
                logging.info("Shot2 상태 진입")

        display = warped.copy()
        if ball_center is not None:
            cx, cy = ball_center
            cv2.putText(display, "Ball", (cx + 10, cy - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
            cv2.circle(display, (cx, cy), 5, (0, 0, 255), -1)

        panel_width = 350
        panel = np.ones((display.shape[0], panel_width, 3), dtype=np.uint8) * 255
        cv2.putText(panel, "Result", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2)
        cv2.putText(panel, f"Status: {state}", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
        cv2.putText(panel, f"FPS: {avg_fps:.2f}", (10, 105), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)

        if ready_center is not None:
            cv2.putText(panel, f"Ready : {ready_center}", (10, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
        if shot_center is not None:
            cv2.putText(panel, f"Shot  : {shot_center}", (10, 180), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
            distance_px = calc_distance(ready_center, shot_center)
            frame_diff = shot_frame - ready_frame
            time_sec = frame_diff / fps if fps > 0 else 0
            speed = distance_px / time_sec if time_sec > 0 else 0
            angle = calc_angle_deg(ready_center, shot_center)
            direction = get_direction_text(angle)
            cv2.putText(panel, f"Speed : {speed:.2f} px/secs", (10, 220), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
            cv2.putText(panel, f"Direction : {direction}", (10, 260), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)

        combined = np.hstack((display, panel))
        last_combined = combined.copy()
        cv2.imshow("Ball Tracking with Camera", combined)

        key = cv2.waitKey(int(1000 / fps))
        if key == 27 or cv2.getWindowProperty("Ball Tracking with Camera", cv2.WND_PROP_VISIBLE) < 1:
            break

    while True:
        if last_combined is not None:
            cv2.imshow("Ball Tracking with Camera", last_combined)
        key = cv2.waitKey(30)
        if key == 27 or cv2.getWindowProperty("Ball Tracking with Camera", cv2.WND_PROP_VISIBLE) < 1:
            break

    # 최종 결과 계산 및 로그 저장
    if state == "Shot2" and ready_center and shot_center:
        distance_px = calc_distance(ready_center, shot_center)
        frame_diff = shot_frame - ready_frame
        time_sec = frame_diff / fps if fps > 0 else 0
        speed = distance_px / time_sec if time_sec > 0 else 0
        angle = calc_angle_deg(ready_center, shot_center)
        direction = get_direction_text(angle)

        result_log.append(f"\n[Final Result]")
        result_log.append(f"Ready Frame: {ready_frame}, Pos: {ready_center}")
        result_log.append(f"Shot  Frame: {shot_frame}, Pos: {shot_center}")
        result_log.append(f"Speed: {speed:.2f} pixels/sec")
        result_log.append(f"Direction: {direction} ({angle:.2f}°)")

        avg_perf = sum(performance_times) / len(performance_times)
        result_log.append(f"Average performance: {avg_perf:.4f} sec")
        result_log.append(f"=== Program ended at {time.strftime('%Y-%m-%d %H:%M:%S')} ===")

        for line in result_log:
            logging.info(line)

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    tracking()
