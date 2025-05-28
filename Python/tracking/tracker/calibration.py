import numpy as np
import os
import logging
import cv2

def load_calibration(base_dir):
    calib_path = os.path.join(base_dir, 'camSetResult')
    try:
        mtx = np.load(os.path.join(calib_path, 'camera_matrix.npy'))
        dist = np.load(os.path.join(calib_path, 'dist_coeffs.npy'))
        return mtx, dist
    except Exception as e:
        logging.error(f"[ERROR] 캘리브레이션 파일 불러오기 실패: {e}")
        exit()

def load_roi_and_perspective(base_dir):
    roi_file = os.path.join(base_dir, 'camSetResult', 'roiWithPerspective.txt')
    if not os.path.exists(roi_file):
        logging.error(f"[ERROR] ROI 설정 파일이 존재하지 않습니다: {roi_file}")
        exit()

    with open(roi_file, 'r') as f:
        lines = f.readlines()
        if len(lines) != 4:
            logging.error("[ERROR] ROI 설정 파일에 좌표가 4개 존재하지 않습니다.")
            exit()

        points = [tuple(map(int, line.strip().split())) for line in lines]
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
