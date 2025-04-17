# 1번 좌표 : 좌상단
# 2번 좌표 : 우상단
# 3번 좌표 : 좌하단
# 4번 좌표 : 우하단

import cv2
import logging
import os
import sys
import numpy as np

# 상위 디렉토리에서 connectedCam 모듈 import
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import connectedCam

points = []

def mouse_callback(event, x, y, flags, param):
    global points
    if event == cv2.EVENT_LBUTTONDOWN and len(points) < 4:
        points.append((x, y))
        print(f"Point {len(points)}: ({x}, {y})")

def setRoiWithPerspectivePoints():
    global points

    camNum = connectedCam.setCamNum()
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    result_file = os.path.join(base_dir, 'camSetResult', 'roiWithPerspective.txt')
    log_file = os.path.join(base_dir, 'log', 'debug.log')

    # 로그 설정
    logging.basicConfig(filename=log_file, level=logging.INFO,
                        format='%(asctime)s - %(levelname)s - %(message)s')

    cap = cv2.VideoCapture(camNum)
    if not cap.isOpened():
        logging.error("카메라를 열 수 없습니다.")
        return

    cv2.namedWindow("Select 4 Perspective Points")
    cv2.setMouseCallback("Select 4 Perspective Points", mouse_callback)

    matrix = None
    roi = None
    config_saved = False

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        temp = frame.copy()

        if len(points) < 4:
            for idx, pt in enumerate(points):
                cv2.circle(temp, pt, 5, (0, 255, 0), -1)
                cv2.putText(temp, str(idx+1), (pt[0]+10, pt[1]),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            cv2.imshow("Select 4 Perspective Points", temp)
        else:
            if not config_saved:
                # 파일 저장
                with open(result_file, 'w') as f:
                    for pt in points:
                        f.write(f"{pt[0]} {pt[1]}\n")
                print("✔ 4개 좌표 저장 완료 (roiWithPerspective.txt)")

                # 투시변환 계산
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
                config_saved = True

            # 투시변환 + ROI 적용 결과 표시
            warped = cv2.warpPerspective(frame, matrix, (roi[2], roi[3]))
            cv2.putText(warped, "설정 완료! ESC 종료 / R 재설정", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            cv2.imshow("Select 4 Perspective Points", warped)

        key = cv2.waitKey(1) & 0xFF
        if key == 27:  # ESC
            break
        elif key == ord('r'):
            print("↺ 포인트 재설정")
            points.clear()
            config_saved = False
            matrix = None
            roi = None

    cap.release()
    cv2.destroyAllWindows()
    return None

# setRoiWithPerspectivePoints()
