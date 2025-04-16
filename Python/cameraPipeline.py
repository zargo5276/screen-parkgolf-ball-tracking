import cv2
import numpy as np

def load_roi(filename='roi_config.txt'):
    with open(filename, 'r') as f:
        x, y, w, h = map(int, f.readline().split())
    return x, y, w, h

def load_perspective_points(filename='perspective_config.txt'):
    points = []
    with open(filename, 'r') as f:
        for line in f:
            x, y = map(int, line.strip().split())
            points.append([x, y])
    if len(points) != 4:
        raise ValueError("투시 변환 포인트는 4개여야 합니다.")
    return np.float32(points)

def load_calibration(filename='calibration_data/calibration.yaml'):
    fs = cv2.FileStorage(filename, cv2.FILE_STORAGE_READ)
    camera_matrix = fs.getNode("camera_matrix").mat()
    dist_coeffs = fs.getNode("dist_coeffs").mat()
    fs.release()
    return camera_matrix, dist_coeffs

def camera_setting(frame, roi, perspective_points, camera_matrix, dist_coeffs, output_size=(640, 480)):
    # 카메라 왜곡 제거 (캘리브레이션 적용)
    undistorted = cv2.undistort(frame, camera_matrix, dist_coeffs)

    # ROI 적용
    x, y, w, h = roi # roi 부분만큼 잘라냄
    roi_frame = undistorted[y:y+h, x:x+w] # 이미지의 y축 범위, x축 범위에 따라 자름

    # Perspective 변환
    dst_points = np.float32([
        [0, 0], # 좌측상단
        [output_size[0], 0], # 우측상단
        [0, output_size[1]], # 좌측하단
        [output_size[0], output_size[1]] #우측하단
    ])

    matrix = cv2.getPerspectiveTransform(perspective_points, dst_points) # 원래의 4점에서 목표 사각형으로 좌표변환을 위하 행렬
    warped = cv2.warpPerspective(roi_frame, matrix, output_size) # 위에서 계산한 행렬을 기반으로 시점 변경

    return warped # 최종결과 반환
