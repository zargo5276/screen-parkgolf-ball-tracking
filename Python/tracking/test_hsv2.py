# ROI, Perspective 제외

import cv2
import numpy as np
import os
import logging
import math

### 📌 전역 변수 및 로그 설정
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
log_file = os.path.join(base_dir, 'log', 'debug.log')

logging.basicConfig(filename=log_file, level=logging.WARNING,
                    format='%(asctime)s - %(levelname)s - %(filename)s - %(message)s')

### 📌 공 탐지 함수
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

### 📌 HSV 범위 자동 추출 함수
def get_hsv_range(hsv_img, center, radius=10, margin=10):
    x, y = center
    r = radius
    sample = hsv_img[max(y - r, 0):y + r, max(x - r, 0):x + r]
    h, s, v = cv2.split(sample)
    h_mean, s_mean, v_mean = int(np.mean(h)), int(np.mean(s)), int(np.mean(v))
    lower = np.array([max(h_mean - margin, 0), max(s_mean - 60, 50), max(v_mean - 60, 50)])
    upper = np.array([min(h_mean + margin, 179), min(s_mean + 60, 255), min(v_mean + 60, 255)])
    return lower, upper

### 📌 메인 트래킹 루프
def tracking_main():
    video_path = os.path.join(base_dir, 'testvideo', 'test5.mp4')
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        logging.error(f"[ERROR] 비디오를 열 수 없습니다: {video_path}")
        exit()

    last_pos = None
    stop_counter = 0
    ready_state = False
    ready_point = None
    shot1_point = None
    shot2_point = None
    not_found_counter = 0
    current_state = "Tracking..."

    hsv_lower = None
    hsv_upper = None
    hsv_locked = False

    while True:
        ret, frame = cap.read()
        if not ret:
            print("영상 끝")
            break

        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        if not hsv_locked:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            blur = cv2.GaussianBlur(gray, (7, 7), 0)
            _, thresh = cv2.threshold(blur, 50, 255, cv2.THRESH_BINARY)
            display_frame = frame.copy()
        else:
            mask = cv2.inRange(hsv, hsv_lower, hsv_upper)
            kernel = np.ones((5, 5), np.uint8)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
            thresh = mask
            filtered = cv2.bitwise_and(frame, frame, mask=thresh)
            display_frame = filtered.copy()

        ball_center = detect_ball(thresh)

        if ball_center is not None:
            not_found_counter = 0

            if not hsv_locked:
                hsv_lower, hsv_upper = get_hsv_range(hsv, ball_center)
                print("공 색상 HSV 추출 완료:", hsv_lower, hsv_upper)
                hsv_locked = True

            if last_pos is not None:
                dx = ball_center[0] - last_pos[0]
                dy = ball_center[1] - last_pos[1]
                dist = math.hypot(dx, dy)

                if dist < 5:
                    stop_counter += 1
                else:
                    stop_counter = 0
                    ready_state = False
            else:
                stop_counter += 1

            last_pos = ball_center

            cv2.circle(display_frame, ball_center, 10, (0, 255, 0), 2)
            cv2.putText(display_frame, "Ball", (ball_center[0] + 10, ball_center[1] - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

            if stop_counter >= 15 and not ready_state:
                current_state = "Ready"
                print("Ready")
                ready_state = True
                ready_point = ball_center

            elif ready_state and shot1_point is None and stop_counter < 3:
                current_state = "Shot1"
                print("Shot1")
                shot1_point = ball_center

            elif ready_state and shot1_point is not None:
                current_state = "Tracking..."
                not_found_counter = 0

        else:
            not_found_counter += 1

            if shot1_point is not None and not_found_counter >= 3:
                current_state = "Shot2"
                print("Shot2")
                shot2_point = last_pos

                if ready_point and shot2_point:
                    dx = shot2_point[0] - ready_point[0]
                    dy = shot2_point[1] - ready_point[1]
                    dist = math.hypot(dx, dy)
                    direction = (dx, dy)
                    print(f"Result: Distance={dist:.2f}, Direction={direction}")
                break

        cv2.putText(display_frame, f"State: {current_state}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 255), 2)

        cv2.imshow("Tracking", display_frame)
        key = cv2.waitKey(30)
        if key == 27:
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    tracking_main()
