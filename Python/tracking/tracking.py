import cv2
import numpy as np
import os
import logging
import Python.camSetting.connectedCam as connectedCam

# 로그 설정
logging.basicConfig(filename='../log/debug.log', level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')

# roiWithPerspective.txt 로드 및 ROI/Perspective 계산
def load_perspective_and_roi(file_path='../camSetResult/roiWithPerspective.txt'):
    if not os.path.exists(file_path):
        logging.error(f"{file_path} 파일을 찾을 수 없습니다.")
        return None, None

    try:
        points = np.loadtxt(file_path, dtype=np.float32)
        if points.shape != (4, 2):
            logging.error("파일 포맷 오류: 4개의 좌표쌍이 필요합니다.")
            return None, None

        x_min, y_min = np.min(points, axis=0)
        x_max, y_max = np.max(points, axis=0)
        roi = (int(x_min), int(y_min), int(x_max - x_min), int(y_max - y_min))

        dst_pts = np.float32([
            [0, 0],
            [roi[2], 0],
            [0, roi[3]],
            [roi[2], roi[3]]
        ])
        matrix = cv2.getPerspectiveTransform(points, dst_pts)
        return matrix, roi
    except Exception as e:
        logging.error(f"ROI/Perspective 로딩 오류: {e}")
        return None, None

# 공 탐지 함수
def preprocess_and_detect(frame, background, roi):
    x, y, w, h = roi
    roi_frame = frame[y:y+h, x:x+w]
    gray = cv2.cvtColor(roi_frame, cv2.COLOR_BGR2GRAY)
    diff = cv2.absdiff(gray, background)
    _, fg_mask = cv2.threshold(diff, 30, 255, cv2.THRESH_BINARY)
    fg_mask = cv2.GaussianBlur(fg_mask, (5, 5), 0)

    contours, _ = cv2.findContours(fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    best_circle = None
    best_circularity = 0
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < 50:
            continue
        (bx, by), radius = cv2.minEnclosingCircle(cnt)
        if not (5 <= radius <= 30):
            continue
        perimeter = cv2.arcLength(cnt, True)
        if perimeter == 0:
            continue
        circularity = 4 * np.pi * area / (perimeter ** 2)
        if circularity > best_circularity:
            best_circle = (int(bx), int(by))
            best_circularity = circularity
    return best_circle, fg_mask

# 메인 실행 함수
def run_tracking(live=False, test_video='../../TestVideo/Test_1.mp4'):
    matrix, roi = load_perspective_and_roi()
    if matrix is None or roi is None:
        print("ROI 또는 투시변환 정보를 불러오지 못했습니다.")
        return

    cap = cv2.VideoCapture(connectedCam.setCamNum() if live else test_video)
    if not cap.isOpened():
        logging.error("카메라 또는 영상 열기 실패")
        return

    # 배경 프레임 설정
    ret, first_frame = cap.read()
    if not ret:
        logging.error("첫 프레임 읽기 실패")
        return
    warped = cv2.warpPerspective(first_frame, matrix, (first_frame.shape[1], first_frame.shape[0]))
    x, y, w, h = roi
    background = cv2.cvtColor(warped[y:y+h, x:x+w], cv2.COLOR_BGR2GRAY)

    # 상태 변수 초기화
    ready_state = False
    stop_counter = 0
    undetected_counter = 0
    previous_position = None
    shot1_position = None

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        warped = cv2.warpPerspective(frame, matrix, (frame.shape[1], frame.shape[0]))
        ball_pos, fg_mask = preprocess_and_detect(warped, background, roi)

        if ball_pos:
            if previous_position:
                dist = np.linalg.norm(np.array(ball_pos) - np.array(previous_position))
                stop_counter = stop_counter + 1 if dist < 3 else 0
            previous_position = ball_pos

            if stop_counter > 10 and not ready_state:
                print("▶ Ready 상태")
                logging.info("Ready 상태 감지: 위치 %s", ball_pos)
                ready_state = True
                shot1_position = ball_pos
                continue

            if ready_state:
                move_dist = np.linalg.norm(np.array(ball_pos) - np.array(shot1_position))
                if move_dist > 5:
                    print("▶ Shot1 상태")
                    logging.info("Shot1 감지: 이동 거리 %.2f", move_dist)
                    if cv2.countNonZero(fg_mask) < 10:
                        undetected_counter += 1
                        if undetected_counter > 3:
                            print("▶ Shot2 상태")
                            logging.info("Shot2 감지: 연속 미탐지")
                            break
                    else:
                        undetected_counter = 0
                else:
                    undetected_counter = 0
        else:
            undetected_counter += 1
            if undetected_counter > 3 and ready_state:
                print("▶ Shot2 상태")
                logging.info("Shot2 감지: 연속 미탐지")
                break

    cap.release()
    cv2.destroyAllWindows()

# 실행부
if __name__ == "__main__":
    # run_tracking(live=True)  # 실시간 카메라 사용
    run_tracking(live=False)  # 녹화 영상 사용
