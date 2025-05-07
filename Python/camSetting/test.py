### => 구역 구분
# => 코드 주석

import cv2
import numpy as np
import os
import logging
import connectedCam

### 전역변수 선언
READY_COUNT_THRESHOLD = 30       # Ready 상태 판정용 정지 카운트 임계값
LOST_COUNT_THRESHOLD = 3         # Shot2 판정용 연속 미탐지 임계값
MOVE_THRESHOLD = 5               # 이동 거리 임계값 (pixels)

# ROI, 투시변환 불러오기 함수
def loadROIAndMatrix():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    result_file = os.path.join(base_dir, 'camSetResult', 'roiWithPerspective.txt')

    points = []
    with open(result_file, 'r') as f:
        for line in f:
            x, y = map(int, line.strip().split())
            points.append((x, y))

    x_min = min(p[0] for p in points)
    y_min = min(p[1] for p in points)
    x_max = max(p[0] for p in points)
    y_max = max(p[1] for p in points)
    roi = (x_min, y_min, x_max - x_min, y_max - y_min)

    src_pts = np.float32(points)
    dst_pts = np.float32([
        [0, 0],
        [roi[2], 0],
        [0, roi[3]],
        [roi[2], roi[3]]
    ])
    matrix = cv2.getPerspectiveTransform(src_pts, dst_pts)

    return roi, matrix

# 원형성 판단 함수
def circularity(contour):
    area = cv2.contourArea(contour)
    perimeter = cv2.arcLength(contour, True)
    if perimeter == 0:
        return 0
    return 4 * np.pi * (area / (perimeter * perimeter))

# 거리 계산 함수
def calc_distance(p1, p2):
    return np.linalg.norm(np.array(p1) - np.array(p2))

# 메인 Tracking 함수
def tracking():
    ### 선언 구역
    roi, matrix = loadROIAndMatrix()

    camNum = connectedCam.setCamNum()
    cap = cv2.VideoCapture(camNum)

    if not cap.isOpened():
        print("Can't open camera.")
        exit()

    background = None
    prev_center = None
    stop_counter = 0
    lost_counter = 0
    state = "INIT"

    ### 동작 구역
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame.")
            break

        # 투시변환 + ROI 적용
        warped = cv2.warpPerspective(frame, matrix, (roi[2], roi[3]))

        # 그레이스케일 변환
        gray = cv2.cvtColor(warped, cv2.COLOR_BGR2GRAY)

        # 초기 배경 설정
        if background is None:
            background = gray.copy()
            continue

        # 배경 차이로 객체 검출
        diff = cv2.absdiff(background, gray)
        _, thresh = cv2.threshold(diff, 30, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        candidates = []
        for cnt in contours:
            if cv2.contourArea(cnt) < 50:
                continue
            circ = circularity(cnt)
            if circ > 0.7:
                candidates.append(cnt)

        # 가장 원형성 높은 후보 선택
        ball_center = None
        if candidates:
            best_cnt = max(candidates, key=lambda c: circularity(c))
            (x, y), radius = cv2.minEnclosingCircle(best_cnt)
            ball_center = (int(x), int(y))

        # Ready/Shot1/Shot2 판단
        if ball_center:
            if prev_center:
                dist = calc_distance(ball_center, prev_center)
                if dist < MOVE_THRESHOLD:
                    stop_counter += 1
                else:
                    stop_counter = 0
                    lost_counter = 0
            else:
                stop_counter += 1

            prev_center = ball_center

            if state == "INIT" or state == "READY":
                if stop_counter >= READY_COUNT_THRESHOLD:
                    print("Ready")
                    ready_pos = ball_center
                    state = "READY"
            elif state == "SHOT1":
                lost_counter = 0  # 공이 다시 잡히면 미탐지 카운터 리셋

            # 이동 시작
            if state == "READY" and stop_counter == 0:
                print("Shot1")
                shot1_pos = ball_center
                state = "SHOT1"

        else:
            if state == "SHOT1":
                lost_counter += 1
                if lost_counter >= LOST_COUNT_THRESHOLD:
                    print("Shot2")
                    shot2_pos = prev_center

                    # 속도 및 방향 계산
                    dx = shot2_pos[0] - shot1_pos[0]
                    dy = shot2_pos[1] - shot1_pos[1]
                    speed = np.sqrt(dx**2 + dy**2)
                    angle = np.degrees(np.arctan2(dy, dx))

                    print(f"Speed: {speed:.2f} pixels/frame")
                    print(f"Direction: {angle:.2f} degrees")

                    break  # 프로그램 종료

        # 화면 출력
        if ball_center:
            cv2.circle(warped, ball_center, 5, (0, 255, 0), -1)
        cv2.imshow("Tracking", warped)

        if cv2.waitKey(1) & 0xFF == 27:  # ESC
            break

    ### 초기화 구역
    cap.release()
    cv2.destroyAllWindows()

### 테스트 구역
if __name__ == "__main__":
    tracking()
