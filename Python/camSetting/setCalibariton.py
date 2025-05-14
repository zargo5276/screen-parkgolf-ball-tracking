import cv2
import numpy as np
import glob
import os
import logging

### 📌 전역 경로 및 로그 설정
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
calib_image_dir = os.path.join(base_dir, 'camSetting', 'calib_images')
save_path = os.path.join(base_dir, 'camSetResult')
log_file = os.path.join(base_dir, 'log', 'debug.log')

logging.basicConfig(filename=log_file, level=logging.WARNING,
                    format='%(asctime)s - %(levelname)s - %(filename)s - %(message)s')

### 📌 캘리브레이션 함수
def setCalibrate(chessboard_size=(8, 6), square_size=30.0):
    cols, rows = chessboard_size
    objp = np.zeros((rows * cols, 3), np.float32)
    objp[:, :2] = np.mgrid[0:cols, 0:rows].T.reshape(-1, 2) * square_size

    objpoints = []  # 3D 실제 좌표
    imgpoints = []  # 2D 이미지 좌표

    image_paths = glob.glob(os.path.join(calib_image_dir, '*.jpg'))

    if not image_paths:
        logging.error(f"[ERROR] '{calib_image_dir}' 폴더에 캘리브레이션 이미지가 없습니다.")
        print(f"[ERROR] '{calib_image_dir}' 폴더에 캘리브레이션 이미지가 없습니다.")
        return

    success_list = []
    fail_list = []

    for path in image_paths:
        img = cv2.imread(path)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        ret, corners = cv2.findChessboardCorners(gray, (cols, rows), None)

        filename = os.path.basename(path)
        if ret:
            success_list.append(filename)
            objpoints.append(objp)

            refined_corners = cv2.cornerSubPix(
                gray, corners, (11, 11), (-1, -1),
                criteria=(cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
            )
            imgpoints.append(refined_corners)

            cv2.drawChessboardCorners(img, (cols, rows), refined_corners, ret)
            resized = cv2.resize(img, None, fx=0.2, fy=0.2)
            cv2.imshow('Detected Corners', resized)
            cv2.waitKey(100)
        else:
            fail_list.append(filename)

    cv2.destroyAllWindows()

    print("\n========== 요약 ==========")
    print(f"총 이미지 수: {len(image_paths)}")
    print(f"성공: {len(success_list)}장")
    print(f"실패: {len(fail_list)}장")
    if fail_list:
        print("인식 실패 이미지 목록:")
        for f in fail_list:
            print(f" - {f}")
    print("==========================")

    if not success_list:
        logging.error("[ERROR] 인식에 성공한 이미지가 없습니다. 캘리브레이션 중단.")
        return

    # 🔧 카메라 캘리브레이션
    ret, mtx, dist, _, _ = cv2.calibrateCamera(objpoints, imgpoints, gray.shape[::-1], None, None)

    print(f"\n[INFO] RMS Error: {ret}")
    print(f"[INFO] Camera Matrix:\n{mtx}")
    print(f"[INFO] Distortion Coefficients:\n{dist}")

    if not os.path.exists(save_path):
        os.makedirs(save_path)

    np.save(os.path.join(save_path, 'camera_matrix.npy'), mtx)
    np.save(os.path.join(save_path, 'dist_coeffs.npy'), dist)

    print(f"\n[INFO] 캘리브레이션 결과 저장 완료: {save_path}/")

### 📌 테스트 실행
if __name__ == "__main__":
    setCalibrate()