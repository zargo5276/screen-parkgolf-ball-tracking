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

### 📌 ROI 및 투시변환 행렬 불러오기
def load_roi_and_perspective():
    roi_file = os.path.join(base_dir, 'camSetResult', 'roiWithPerspective.txt')
    if not os.path.exists(roi_file):
        logging.error(f"[ERROR] ROI 설정 파일이 존재하지 않습니다: {roi_file}")
        exit()

    try:
        with open(roi_file, 'r') as f:
            lines = f.readlines()
            if len(lines) != 4:
                logging.error("[ERROR] ROI 설정 파일에 좌표가 4개 존재하지 않습니다.")
                exit()
            points = [tuple(map(int, line.strip().split())) for line in lines]

        # ROI 좌표 계산 (사각형 영역)
        x_min = min(p[0] for p in points)
        y_min = min(p[1] for p in points)
        x_max = max(p[0] for p in points)
        y_max = max(p[1] for p in points)
        roi = (x_min, y_min, x_max - x_min, y_max - y_min)

        # 투시변환 행렬 계산
        src_pts = np.float32(points)
        dst_pts = np.float32([[0, 0], [roi[2], 0], [0, roi[3]], [roi[2], roi[3]]])
        matrix = cv2.getPerspectiveTransform(src_pts, dst_pts)
        return roi, matrix

    except Exception as e:
        logging.error(f"[ERROR] ROI 및 투시변환 불러오기 실패: {e}")
        exit()

### 📌 공 탐지 함수
# 이진화된 이미지에서 원형 객체를 찾아 공 후보를 판별
def detect_ball(frame):
    contours, _ = cv2.findContours(frame, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    min_circularity = 0.7  # 원형 정도 기준
    min_radius = 5         # 최소 반지름
    max_radius = 100       # 최대 반지름
    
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

    # 공 중심 좌표를 기준으로 반경 r만큼 주변 영역을 잘라냄 (2r x 2r 영역)
    sample = hsv_img[max(y - r, 0):y + r, max(x - r, 0):x + r]

    # 잘라낸 부분의 HSV 채널을 나눔
    h, s, v = cv2.split(sample)

    # 각각의 채널(H, S, V)에 대해 평균값을 계산
    h_mean, s_mean, v_mean = int(np.mean(h)), int(np.mean(s)), int(np.mean(v))

    lower = np.array([max(h_mean - margin, 0), max(s_mean - 60, 50), max(v_mean - 60, 50)])
    upper = np.array([min(h_mean + margin, 179), min(s_mean + 60, 255), min(v_mean + 60, 255)])
    return lower, upper # cv2.inRange()에 사용

### 📌 메인 트래킹 루프
# 1. 카메라 영상에서 공의 위치를 프레임별로 추적
# 2. Ready, Shot1, Shot2 상태 판단
# 3. 이동 거리 및 방향 계산
def tracking_main():
    roi, perspective_matrix = load_roi_and_perspective()
    video_path = os.path.join(base_dir, 'testvideo', 'test3.mp4')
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

        # ROI 및 투시변환 적용
        warped = cv2.warpPerspective(frame, perspective_matrix, (roi[2], roi[3]))
        # warped된 이미지의 BGR 컬러를 HSV(색상, 채도, 명도) 색공간으로 변환
        hsv = cv2.cvtColor(warped, cv2.COLOR_BGR2HSV)

        if not hsv_locked:
            # 초기 프레임에서는 Grayscale로 탐지
            gray = cv2.cvtColor(warped, cv2.COLOR_BGR2GRAY)
            blur = cv2.GaussianBlur(gray, (7, 7), 0)
            _, thresh = cv2.threshold(blur, 50, 255, cv2.THRESH_BINARY)
            display_frame = warped.copy()  # 원본 영상 표시
        else:
            # HSV 기반 필터링
            mask = cv2.inRange(hsv, hsv_lower, hsv_upper) # 이미지, 하한값, 상한값
            kernel = np.ones((5, 5), np.uint8) #  마스크에 적용할 모폴로지 연산에서 잡음 제거 및 형태 복원을 위한 커널
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel) # 작은 점/잡음 제거
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel) # 내부 구멍 메우기 + 작은 틈 연결
            thresh = mask # 전처리된 마스크를 이진 이미지로 설정, 이후 detect_ball에서 사용
            # 필터링된 컬러 영상
            filtered = cv2.bitwise_and(warped, warped, mask=thresh) # 공 이외의 배경은 제거됨
            display_frame = filtered.copy() # display_frame에 복사해서 공 표시, 상태 텍스트를 그림

        # 공 탐지
        ball_center = detect_ball(thresh)

        if ball_center is not None:
            not_found_counter = 0

            if not hsv_locked:
                # 공의 색상 범위 고정
                hsv_lower, hsv_upper = get_hsv_range(hsv, ball_center)
                print("공 색상 HSV 추출 완료:", hsv_lower, hsv_upper)
                hsv_locked = True

            # 이동 거리 계산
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

            # 공 표시
            cv2.circle(display_frame, ball_center, 10, (0, 255, 0), 2)
            cv2.putText(display_frame, "Ball", (ball_center[0] + 10, ball_center[1] - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

            # 상태 판단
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

                    # 결과 출력
                    print(f"Result: Distance={dist:.2f}, Direction={direction}")
                
                break # 추적 종료

        # 현재 상태 화면에 표시
        cv2.putText(display_frame, f"State: {current_state}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 255), 2)

        # ESC 키 입력 시 종료
        cv2.imshow("Tracking", display_frame)
        key = cv2.waitKey(30)
        if key == 27:
            break

    # 자원 해제
    cap.release()
    cv2.destroyAllWindows()

### 📌 실행 시작점
if __name__ == "__main__":
    tracking_main()
