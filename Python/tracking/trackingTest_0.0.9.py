import cv2
import numpy as np
import os
import logging
import math
import time
from collections import deque

### 전역 변수 및 로그 설정
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
log_dir = os.path.join(base_dir, 'log')
log_file = os.path.join(log_dir, 'result.txt')
os.makedirs(log_dir, exist_ok=True)

logging.basicConfig(filename=log_file, level=logging.INFO,
                    format='%(message)s', encoding='utf-8')

# 프로그램 시작 시간 로그 기록
logging.info(f"\n\n=== Program started at {time.strftime('%Y-%m-%d %H:%M:%S')} ===")

### 거리 계산 함수
def calc_distance(p1, p2):
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

### 평균 좌표 계산 함수
def get_average_center(positions):
    xs, ys = zip(*positions)
    return (sum(xs) // len(xs), sum(ys) // len(ys))

### 각도 계산 함수 (기준: 위쪽)
def calc_angle_deg(p1, p2):
    dx = p2[0] - p1[0]
    dy = p1[1] - p2[1]
    angle_rad = math.atan2(dx, dy)
    angle_deg = math.degrees(angle_rad)
    return angle_deg

### 방향 텍스트 반환 함수
def get_direction_text(angle):
    if -22.5 < angle <= 22.5:
        return "Forward"
    elif 22.5 < angle <= 67.5:
        return "Forward-Right"
    elif 67.5 < angle <= 112.5:
        return "Right"
    elif 112.5 < angle <= 157.5:
        return "Backward-Right"
    elif angle > 157.5 or angle <= -157.5:
        return "Backward"
    elif -157.5 < angle <= -112.5:
        return "Backward-Left"
    elif -112.5 < angle <= -67.5:
        return "Left"
    elif -67.5 < angle <= -22.5:
        return "Forward-Left"
    else:
        return "Unknown"

### 공 탐지 함수
def detect_ball(frame):
    contours, _ = cv2.findContours(frame, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    min_circularity = 0.7
    min_radius = 5
    max_radius = 100
    best_center = None

    for contour in contours:
        ((x, y), radius) = cv2.minEnclosingCircle(contour)
        if radius < min_radius or radius > max_radius:
            continue
        area = cv2.contourArea(contour)
        perimeter = cv2.arcLength(contour, True)
        if perimeter == 0:
            continue
        circularity = 4 * math.pi * area / (perimeter * perimeter)
        if circularity > min_circularity:
            best_center = (int(x), int(y))
    return best_center

### 메인 추적 함수
def simple_tracking():
    video_path = os.path.join(base_dir, 'testvideo', 'test.mp4')
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        logging.error(f"[ERROR] 비디오 열기 실패: {video_path}")
        return

    # 영상 파일의 FPS 메타데이터 읽기
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        fps = 30  # 예외 발생 시 기본값 지정

    # 실시간 FPS 측정용 변수 초기화
    start_time = time.time()
    frame_counter = 0
    avg_fps = 0

    ready_duration_sec = 1.0
    ready_tolerance = 5
    shot_threshold = 15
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

    capture_dir = os.path.join(base_dir, 'capture')
    os.makedirs(capture_dir, exist_ok=True)

    last_combined = None

    while True:
        ret, frame = cap.read()
        if not ret:
            logging.info("[INFO] 영상 종료됨. ESC 입력까지 화면 유지")
            break

        frame_count += 1

        # 실시간 FPS 측정
        frame_counter += 1
        elapsed = time.time() - start_time
        if elapsed >= 1.0:
            avg_fps = frame_counter / elapsed
            frame_counter = 0
            start_time = time.time()

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (7, 7), 0)
        # _, thresh = cv2.threshold(blur, 50, 255, cv2.THRESH_BINARY)

        filename = f"frame_{str(frame_count).zfill(5)}.png"
        save_path = os.path.join(capture_dir, filename)
        cv2.imwrite(save_path, thresh)

        ball_center = detect_ball(thresh)
        if ball_center is not None:
            logging.info(f"[Frame {frame_count}] 현재 공 중심좌표: {ball_center}")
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

                elif state == "Ready":
                    distance = calc_distance(ball_center, ready_center)
                    if distance > shot_threshold:
                        state = "Shot"
                        shot_center = ball_center
                        shot_frame = frame_count
                        logging.info(f"Shot 상태 진입: {shot_center} (Frame: {shot_frame})")

                        distance_px = calc_distance(ready_center, shot_center)
                        frame_diff = shot_frame - ready_frame
                        time_sec = frame_diff / fps if fps > 0 else 0
                        speed = distance_px / time_sec if time_sec > 0 else 0
                        angle = calc_angle_deg(ready_center, shot_center)
                        direction = get_direction_text(angle)

                        result_log.append(f"\n\n[Final Result]")
                        result_log.append(f"Ready Frame: {ready_frame}, Pos: {ready_center}")
                        result_log.append(f"Shot  Frame: {shot_frame}, Pos: {shot_center}")
                        result_log.append(f"Speed: {speed:.2f} pixels/sec")
                        result_log.append(f"Direction: {direction} ({angle:.2f}°)")

        # 시각화
        if ball_center is not None:
            cx, cy = ball_center
            cv2.putText(thresh, "Ball", (cx + 10, cy - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.circle(thresh, (cx, cy), 3, (0, 0, 255), -1)

        # 우측 패널
        panel_width = 300
        panel = np.ones((thresh.shape[0], panel_width), dtype=np.uint8) * 255
        cv2.putText(panel, "Result", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1.0, 0, 2)
        cv2.putText(panel, f"Status: {state}", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, 0, 1)
        cv2.putText(panel, f"FPS: {avg_fps:.2f}", (10, 105), cv2.FONT_HERSHEY_SIMPLEX, 0.6, 0, 1)

        if ready_center is not None:
            cv2.putText(panel, f"Ready : {ready_center}", (10, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.6, 0, 1)
        if shot_center is not None:
            cv2.putText(panel, f"Shot  : {shot_center}", (10, 180), cv2.FONT_HERSHEY_SIMPLEX, 0.6, 0, 1)
            distance_px = calc_distance(ready_center, shot_center)
            frame_diff = shot_frame - ready_frame
            time_sec = frame_diff / fps if fps > 0 else 0
            speed = distance_px / time_sec if time_sec > 0 else 0
            angle = calc_angle_deg(ready_center, shot_center)
            direction = get_direction_text(angle)
            cv2.putText(panel, f"Speed     : {speed:.2f}", (10, 220), cv2.FONT_HERSHEY_SIMPLEX, 0.6, 0, 1)
            cv2.putText(panel, f"Direction : {direction}", (10, 260), cv2.FONT_HERSHEY_SIMPLEX, 0.6, 0, 1)

        combined = np.hstack((thresh, panel))
        last_combined = combined.copy()
        cv2.imshow("Ball Tracking with Info", combined)

        key = cv2.waitKey(int(1000 / fps))
        if key == 27 or cv2.getWindowProperty("Ball Tracking with Info", cv2.WND_PROP_VISIBLE) < 1:
            break

    # 영상이 끝난 후에도 결과 화면 유지
    while True:
        if last_combined is not None:
            cv2.imshow("Ball Tracking with Info", last_combined)
        key = cv2.waitKey(30)
        if key == 27 or cv2.getWindowProperty("Ball Tracking with Info", cv2.WND_PROP_VISIBLE) < 1:
            break

    if result_log:
        for line in result_log:
            logging.info(line)

    logging.info(f"=== Program ended at {time.strftime('%Y-%m-%d %H:%M:%S')} ===")
    cap.release()
    cv2.destroyAllWindows()

### 실행
if __name__ == "__main__":
    simple_tracking()
