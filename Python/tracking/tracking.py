import cv2
import numpy as np
import os
import logging
import math

### 전역 변수 및 로그 설정
# 프로젝트 루트 경로 및 로그 파일 위치 설정
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
log_file = os.path.join(base_dir, 'log', 'debug.log')

# 에러 로그만 기록 (디버깅용)
logging.basicConfig(filename=log_file, level=logging.WARNING,
                    format='%(asctime)s - %(levelname)s - %(filename)s - %(message)s')

### 카메라 번호 불러오기
# 텍스트 파일로부터 카메라 번호를 불러오는 함수
def get_camera_number():
    cam_config_path = os.path.join(base_dir, 'camSetting', 'connectedCam.txt')
    try:
        with open(cam_config_path, 'r') as f:
            num = int(f.readline().strip())
            return num
    except Exception as e:
        logging.error(f"[ERROR] 카메라 번호 읽기 실패: {e}")
        exit()

### 캘리브레이션 값 불러오기
def load_calibration():
    calib_path = os.path.join(base_dir, 'camSetResult')
    try:
        mtx = np.load(os.path.join(calib_path, 'camera_matrix.npy'))
        dist = np.load(os.path.join(calib_path, 'dist_coeffs.npy'))
        return mtx, dist
    except Exception as e:
        logging.error(f"[ERROR] 캘리브레이션 파일 불러오기 실패: {e}")
        exit()

### ROI 및 투시변환 행렬 불러오기
# 저장된 4개 좌표값을 이용해 ROI 영역 설정 및 투시변환 행렬 계산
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
        dst_pts = np.float32([
            [0, 0],
            [roi[2], 0],
            [0, roi[3]],
            [roi[2], roi[3]]
        ])
        matrix = cv2.getPerspectiveTransform(src_pts, dst_pts)
        return roi, matrix

    except Exception as e:
        logging.error(f"[ERROR] ROI 및 투시변환 불러오기 실패: {e}")
        exit()

### 공 탐지 함수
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

    return best_center  # 공 중심 좌표 반환

### 메인 트래킹 루프
# 1. 카메라 영상에서 공의 위치를 프레임별로 추적
# 2. Ready, Shot1, Shot2 상태 판단
# 3. 이동 거리 및 방향 계산
def tracking_main():
    roi, perspective_matrix = load_roi_and_perspective()
    camera_matrix, dist_coeffs = load_calibration()
    camNum = get_camera_number()
    cap = cv2.VideoCapture(camNum)

    if not cap.isOpened():
        logging.error("[ERROR] 카메라를 열 수 없습니다.")
        exit()

    # 상태 추적용 변수
    last_pos = None
    stop_counter = 0
    ready_state = False
    ready_point = None
    shot1_point = None
    shot2_point = None
    not_found_counter = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            logging.error("[ERROR] 프레임을 읽을 수 없습니다.")
            break

        # 캘리브레이션 보정
        undistorted = cv2.undistort(frame, camera_matrix, dist_coeffs)

        # ROI 및 투시변환 적용
        warped = cv2.warpPerspective(undistorted, perspective_matrix, (roi[2], roi[3]))

        resized = cv2.resize(warped, None, fx=0.5, fy=0.5)
        cv2.imshow("Tracking View", resized)

        # 그레이 변환, 블러, 이진화
        gray = cv2.cvtColor(warped, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (7, 7), 0)
        _, thresh = cv2.threshold(blur, 50, 255, cv2.THRESH_BINARY)

        # 공 탐지
        ball_center = detect_ball(thresh)

        if ball_center is not None:
            not_found_counter = 0

            # 이동 거리 계산
            if last_pos is not None:
                dx = ball_center[0] - last_pos[0]
                dy = ball_center[1] - last_pos[1]
                dist = math.hypot(dx, dy)

                # 일정 거리 미만이면 정지 상태로 판단
                if dist < 5:
                    stop_counter += 1
                else:
                    stop_counter = 0
                    ready_state = False
            else:
                stop_counter += 1

            last_pos = ball_center

            # 일정 시간 이상 정지 → Ready 상태로 전환
            if stop_counter >= 15 and not ready_state:
                print("Ready")
                ready_state = True
                ready_point = ball_center

            # Ready 이후 다시 움직이면 Shot1 상태로 전환
            elif ready_state and shot1_point is None and stop_counter < 3:
                print("Shot1")
                shot1_point = ball_center

            elif ready_state and shot1_point is not None:
                not_found_counter = 0  # 계속 추적

        else:
            not_found_counter += 1

            # 일정 시간 이상 공이 안 보이면 Shot2 상태
            if shot1_point is not None and not_found_counter >= 3:
                print("Shot2")
                shot2_point = last_pos

                # Ready → Shot2 거리 및 방향 계산
                if ready_point and shot2_point:
                    dx = shot2_point[0] - ready_point[0]
                    dy = shot2_point[1] - ready_point[1]
                    dist = math.hypot(dx, dy)
                    direction = (dx, dy)

                    # 결과 출력
                    print(f"Result: Distance={dist:.2f}, Direction={direction}")

                break  # 추적 종료

        # ESC 키 입력 시 종료
        key = cv2.waitKey(1) & 0xFF
        if key == 27:
            break

    # 자원 해제
    cap.release()
    cv2.destroyAllWindows()

### 실행 시작점
# 프로그램이 직접 실행될 경우 트래킹 루프 시작
if __name__ == "__main__":
    tracking_main()
