import cv2
import logging
import os
import numpy as np

### 전역변수 선언
points = []

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
result_file = os.path.join(base_dir, 'camSetResult', 'roiWithPerspective.txt')
log_file = os.path.join(base_dir, 'log', 'debug.log')
calib_path = os.path.join(base_dir, 'camSetResult')

logging.basicConfig(filename=log_file, level=logging.WARNING,
                    format='%(asctime)s - %(levelname)s - %(filename)s - %(message)s')

def mouse_callback(event, x, y, flags, param):
    global points
    if event == cv2.EVENT_LBUTTONDOWN and len(points) < 4:
        points.append((x, y))

def load_calibration():
    try:
        mtx = np.load(os.path.join(calib_path, 'camera_matrix.npy'))
        dist = np.load(os.path.join(calib_path, 'dist_coeffs.npy'))
        return mtx, dist
    except Exception as e:
        logging.error(f"[ERROR] 캘리브레이션 파일을 불러올 수 없습니다: {e}")
        exit()

def setROIWithPerspectivePoints(video_path):
    global points

    camera_matrix, dist_coeffs = load_calibration()
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        logging.error(f"Can't open the video file: {video_path}")
        exit()

    cv2.namedWindow("Select 4 Perspective Points", cv2.WINDOW_NORMAL)
    cv2.setMouseCallback("Select 4 Perspective Points", mouse_callback)

    matrix = None
    roi = None
    config_saved = False

    while True:
        status, frame = cap.read()
        if not status:
            break  # 영상 끝까지 읽었으면 종료

        undistorted = cv2.undistort(frame, camera_matrix, dist_coeffs)
        temp = undistorted.copy()

        if len(points) < 4:
            for num, pt in enumerate(points):
                cv2.circle(temp, pt, 5, (0, 255, 0), -1)
                cv2.putText(temp, str(num+1), (pt[0]+10, pt[1]),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            cv2.imshow("Select 4 Perspective Points", temp)

        else:
            if not config_saved:
                with open(result_file, 'w') as f:
                    for pt in points:
                        f.write(f"{pt[0]} {pt[1]}\n")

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

            warped = cv2.warpPerspective(undistorted, matrix, (roi[2], roi[3]))
            cv2.putText(warped, "Completed! Hit the 'ESC' for exit or 'R' for reset.", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            cv2.imshow("Select 4 Perspective Points", warped)

        key = cv2.waitKey(30) & 0xFF
        if key == 27:  # ESC
            break
        elif key == ord('r'):
            points.clear()
            config_saved = False
            matrix = None
            roi = None

    cap.release()
    cv2.destroyAllWindows()
    return None

### 테스트
if __name__ == "__main__":
    video_path = os.path.join(base_dir, 'TestVideo', 'GH010259.mp4')
    setROIWithPerspectivePoints(video_path)
