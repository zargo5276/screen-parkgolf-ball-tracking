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
    to_grayscale
)
from tracker.vision import (
    detect_ball_by_shape,
    detect_ball,
    get_hsv_range
)

def tracking_ready():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    roi, perspective_matrix = load_roi_and_perspective(base_dir)
    camera_matrix, dist_coeffs = load_calibration(base_dir)

    cap = cv2.VideoCapture(1)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)

    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    ready_duration_sec = 1.0
    ready_tolerance = 10
    frame_tolerance = int(fps * ready_duration_sec)
    
    recent_positions = deque(maxlen=frame_tolerance)
    use_shape_detect = True

    frame_count = 0
    hsv_range = None
    ball_center = None

    while True:  # 매 프레임 반복하여 Ready 상태를 판단
        ret, frame = cap.read()
        if not ret:
            break  # 프레임을 읽지 못하면 반복 종료

        undistorted = cv2.undistort(frame, camera_matrix, dist_coeffs)
        warped = cv2.warpPerspective(undistorted, perspective_matrix, (roi[2], roi[3]))
        frame_count += 1
        gray = to_grayscale(warped)

        if use_shape_detect:
            ball_center = detect_ball_by_shape(gray)  # 원형 기반 공 탐지

        if ball_center is not None:
            recent_positions.append(ball_center)  # 최근 위치 기록
            if len(recent_positions) == frame_tolerance:
                # 일정 시간 동안의 평균 위치를 계산
                avg_center = get_average_center(recent_positions)
                deviations = [calc_distance(p, avg_center) for p in recent_positions]
                avg_deviation = sum(deviations) / len(deviations)

                if avg_deviation < ready_tolerance:
                    # 공이 멈췄다고 판단될 경우 Ready 상태 진입
                    ready_center = avg_center
                    ready_frame = frame_count
                    hsv_range = get_hsv_range(warped, ball_center)  # 색상 정보 추출
                    cap.release()
                    cv2.destroyAllWindows()
                    return ready_center, ready_frame, hsv_range, False, ball_center, 0  # Ready 상태 리턴

    cap.release()
    cv2.destroyAllWindows()
    return None, None, None, None, None, -1  # 실패 시 -1 반환

def tracking(ready_center, ready_frame, hsv_range, use_shape_detect=False):
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    roi, perspective_matrix = load_roi_and_perspective(base_dir)
    camera_matrix, dist_coeffs = load_calibration(base_dir)

    cap = cv2.VideoCapture(1)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)

    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    shot_threshold = 30
    not_found_count = 0
    frame_count = 0
    shot_center = None
    shot_frame = 0

    while True:  # 공이 움직이기 시작하는지 감지
        ret, frame = cap.read()
        if not ret:
            break  # 프레임을 읽지 못하면 종료

        undistorted = cv2.undistort(frame, camera_matrix, dist_coeffs)
        warped = cv2.warpPerspective(undistorted, perspective_matrix, (roi[2], roi[3]))
        frame_count += 1
        gray = to_grayscale(warped)

        if use_shape_detect:
            ball_center = detect_ball_by_shape(gray)  # 원형 기반
        else:
            ball_center = detect_ball(warped, hsv_range)  # 색상 기반

        if ball_center is not None:
            distance = calc_distance(ball_center, ready_center)
            if distance > shot_threshold:
                # 공이 일정 거리 이상 이동 시 Shot 상태로 판단
                shot_center = ball_center
                shot_frame = frame_count
                break  # Shot 검출 완료 시 반복 종료
        else:
            not_found_count += 1
            if not_found_count >= 3:
                break  # 연속적으로 공이 탐지되지 않으면 Shot2 상태로 간주하고 종료

    cap.release()
    cv2.destroyAllWindows()

    if ready_center and shot_center:
        # Ready → Shot 거리 및 시간 계산을 통해 속도와 방향 측정
        distance_px = calc_distance(ready_center, shot_center)
        frame_diff = shot_frame - ready_frame
        time_sec = frame_diff / fps if fps > 0 else 0
        speed = distance_px / time_sec if time_sec > 0 else 0
        angle = calc_angle_deg(ready_center, shot_center)
        direction = get_direction_text(angle)
        return speed, direction, 1  # 결과 리턴 (ball_state = 1)

    return None, None, -1  # 실패 시 -1 리턴

if __name__ == "__main__":
    ready_center, ready_frame, hsv_range, use_shape_detect, ball_center, ball_state = tracking_ready()
    if ball_state == 0:
        speed, direction, ball_state = tracking(ready_center, ready_frame, hsv_range, use_shape_detect)
        print(f"Speed: {speed}, Direction: {direction}, BallState: {ball_state}")
