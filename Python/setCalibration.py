# 체스보드
# 캘리브레이션 설정을 ROI, perspective보다 먼저인지 확인.
# ROI, perspective 둘 다, 실행화면 위에 되돌리기 기능같은거 확인해보기.
# cameraPipeline도 재검토
# 

import cv2
import numpy as np
import os
import glob

def calibrate_camera(save_path='calibration_data', chessboard_size=(9, 6), square_size=1.0):
    cols, rows = chessboard_size

    # 3D 실세계 기준 좌표 설정 (Z=0 평면)
    objp = np.zeros((rows * cols, 3), np.float32)
    objp[:, :2] = np.mgrid[0:cols, 0:rows].T.reshape(-1, 2) * square_size

    objpoints = []  # 3D 실제 좌표
    imgpoints = []  # 2D 이미지 상의 좌표

    # 캘리브레이션용 체스보드 이미지들 (확장자 필요에 따라 수정 가능)
    images = glob.glob('calibration_images/*.jpg')
    print(f"불러온 체스보드 이미지 수: {len(images)}")

    for fname in images:
        img = cv2.imread(fname)
        if img is None:
            print(f"[경고] 이미지 로딩 실패: {fname}")
            continue

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        camstatus, corners = cv2.findChessboardCorners(gray, (cols, rows), None)

        if camstatus:
            corners2 = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1),
                criteria=(cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001))
            objpoints.append(objp)
            imgpoints.append(corners2)

            # 코너 시각화 (옵션)
            cv2.drawChessboardCorners(img, (cols, rows), corners2, camstatus)
            cv2.imshow('Detected Corners', img)
            cv2.waitKey(100)
        else:
            print(f"[실패] 코너를 찾지 못함: {fname}")

    cv2.destroyAllWindows()

    if not objpoints:
        print("⚠ 체스보드 코너를 한 장도 찾지 못했습니다. 캘리브레이션 불가.")
        return

    # 카메라 캘리브레이션 수행
    camstatus, camera_matrix, dist_coeffs, rvecs, tvecs = cv2.calibrateCamera(
        objpoints, imgpoints, gray.shape[::-1], None, None)

    print("\n✅ 캘리브레이션 성공!")
    print("카메라 행렬:\n", camera_matrix)
    print("왜곡 계수:\n", dist_coeffs)

    # 저장 경로 생성
    os.makedirs(save_path, exist_ok=True)

    # OpenCV 전용 YAML 포맷으로 저장
    save_file = os.path.join(save_path, "calibration.yaml")
    fs = cv2.FileStorage(save_file, cv2.FILE_STORAGE_WRITE)
    fs.write("camera_matrix", camera_matrix)
    fs.write("dist_coeffs", dist_coeffs)
    fs.release()

    print(f"\n📝 캘리브레이션 결과가 '{save_file}' 에 저장되었습니다.")

    return camera_matrix, dist_coeffs

calibrate_camera