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

logging.info(f"\n\n=== Program started at {time.strftime('%Y-%m-%d %H:%M:%S')} ===")

### 거리 계산 함수
def calc_distance(p1, p2):
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

### 평균 좌표 계산 함수
def get_average_center(positions):
    xs, ys = zip(*positions)
    return (sum(xs) // len(xs), sum(ys) // len(ys))

### 각도 계산 함수
def calc_angle_deg(p1, p2):
    dx = p2[0] - p1[0]
    dy = p1[1] - p2[1]
    angle_rad = math.atan2(dx, dy)
    return math.degrees(angle_rad)

### 방향 텍스트 반환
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

### HoughCircles 기반 공 탐지 함수
def detect_ball(frame):
    blur = cv2.GaussianBlur(frame, (9, 9), 2)
    
    circles = cv2.HoughCircles(
        blur,
        cv2.HOUGH_GRADIENT,
        dp=1.2,               # ① 누적 그래디언트 해상도 비율
        minDist=30,           # ② 탐지된 원 간의 최소 거리
        param1=50,            # ③ 내부 Canny edge 기준값 (고주파)
        param2=30,            # ④ 중심 검출 허용 기준값 (민감도)
        minRadius=5,          # ⑤ 탐지할 원의 최소 반지름
        maxRadius=50          # ⑥ 탐지할 원의 최대 반지름
    )

    if circles is not None:
        circles = np.uint16(np.around(circles))
        x, y, _ = circles[0][0]  # 첫 번째 공만 사용
        return (int(x), int(y))
    return None

### 메인 추적 함수
def simple_tracking():
    video_path = os.path.join(base_dir, 'testvideo', 'test.mp4')
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        logging.error(f"[ERROR] 비디오 열기 실패: {video_path}")
        return

    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        fps = 30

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
    not_found_count = 0
    performance_times = []


    capture_dir = os.path.join(base_dir, 'capture')
    os.makedirs(capture_dir, exist_ok=True)

    last_combined = None

    while True:
        frame_start = time.perf_counter()
        ret, frame = cap.read()
        if not ret:
            logging.info("[INFO] 영상 종료됨. ESC 입력까지 화면 유지")
            break

        frame_count += 1

        frame_counter += 1
        elapsed = time.time() - start_time
        if elapsed >= 1.0:
            avg_fps = frame_counter / elapsed
            frame_counter = 0
            start_time = time.time()

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        filename = f"frame_{str(frame_count).zfill(5)}.png"
        save_path = os.path.join(capture_dir, filename)
        cv2.imwrite(save_path, gray)

        ball_center = detect_ball(gray)
        frame_end = time.perf_counter()
        frame_time = frame_end - frame_start
        performance_times.append(frame_time)

        if ball_center is not None:
            not_found_count = 0  # 감지 성공 시 리셋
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
        else:
            not_found_count += 1
            logging.info(f"[Frame {frame_count}] 공 미탐지, 프레임 처리 시간: {frame_time:.4f} sec")
            if state == "Shot" and not_found_count >= 3: 
                logging.info("Shot2 상태 진입")
                if ready_center and shot_center:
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
                break
            
        # 시각화
        display = frame.copy()
        if ball_center is not None:
            cx, cy = ball_center
            cv2.putText(display, "Ball", (cx + 10, cy - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
            cv2.circle(display, (cx, cy), 5, (0, 0, 255), -1)

        panel_width = 300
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
            cv2.putText(panel, f"Speed     : {speed:.2f}", (10, 220), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
            cv2.putText(panel, f"Direction : {direction}", (10, 260), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)

        combined = np.hstack((display, panel))
        last_combined = combined.copy()
        cv2.imshow("Ball Tracking with Info", combined)

        key = cv2.waitKey(int(1000 / fps))
        if key == 27 or cv2.getWindowProperty("Ball Tracking with Info", cv2.WND_PROP_VISIBLE) < 1:
            break
            
    while True:
        if last_combined is not None:
            cv2.imshow("Ball Tracking with Info", last_combined)
        key = cv2.waitKey(30)
        if key == 27 or cv2.getWindowProperty("Ball Tracking with Info", cv2.WND_PROP_VISIBLE) < 1:
            break

    if result_log:
        for line in result_log:
            logging.info(line)
    if performance_times:
        avg_perf = sum(performance_times) / len(performance_times)
        logging.info(f"Average performance: {avg_perf:.4f} sec")

    logging.info(f"=== Program ended at {time.strftime('%Y-%m-%d %H:%M:%S')} ===")
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    simple_tracking()