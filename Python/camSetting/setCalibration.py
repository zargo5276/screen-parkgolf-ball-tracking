# Calibration은 실제 위치와 사진 속 위치를 비교해서 
# 렌즈의 특성을 수학적으로 추정하는 작업
# 그렇기 때문에 실제 위치(objpoints)가 필요함.

# 캘리브레이션 설정을 ROI, perspective보다 먼저인지 확인.
# ROI, perspective 둘 다, 실행화면 위에 되돌리기 기능같은거 확인해보기.
# cameraPipeline도 재검토



import cv2
import numpy as np
import os
import glob
import logging

def setCalibrate(save_path='calibration_data', chessboard_size=(9, 6), square_size=1.0):
    
    logging.basicConfig(filename='debug.log', level=logging.INFO,
                        format='%(asctime)s - %(levelname)s - %(message)s')
    
    cols, rows = chessboard_size

    # 3D 실세계 기준 좌표 설정 (Z=0 평면)
    objp = np.zeros((rows * cols, 3), np.float32) # 체스보드의 모든 코너 점에 대해 (x, y, z) 좌표를 저장할 배열
    # 2차원 격자 좌표 생성
    objp[:, :2] = np.mgrid[0:cols, 0:rows].T.reshape(-1, 2) * square_size # 2차원 배열을 반환하고 전치,
    # 이후 평탄화하여 왼쪽위부터 오른쪽아래로 배열을 나열하고 각 좌표에 실제 사각형 길이를 곱함(실제 거리 기준 좌표로 변환)

    objpoints = []  # 실제 세상의 3D 좌표(실제 체스보드 코너 위치)
    imgpoints = []  # 이미지에서의 2D 좌표(사진에서 감지된 코너 위치)

    # 캘리브레이션용 체스보드 이미지들 (확장자 필요에 따라 수정 가능)
    images = glob.glob('calibration_images/*.jpg') # 모든 파일 이름을 리스트로 반환
    if not images:
        logging.error("캘리브레이션 이미지가 없습니다.")
        return None

    for fname in images: # 경로를 하나 씩 읽어옴
        img = cv2.imread(fname) # 해당 경로의 이미지 저장
        if img is None:
            logging.warning(f"이미지 로딩 실패: {fname}")
            continue

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) # 캘리브레이션 이전에 공통 전처리 할 예정
        corners_found, corners_coordinate = cv2.findChessboardCorners(gray, (cols, rows), None) # 코너 발견여부, 검출된 코너 위치 저장

        if corners_found: # 코너를 찾으면
            corners = cv2.cornerSubPix(gray, corners_coordinate, (11, 11), (-1, -1), # pixel단위(정수)의 코너 위치를 더 정확하게 조정함
                criteria=(cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)) # 30번 이하, 오차 0.001 이하일 때 멈춤
            objpoints.append(objp) # 실제 위치 (x, y, 0)
            imgpoints.append(corners) # 서브픽셀 보정된 코너 좌표 (2D 이미지 좌표)

            # 코너 시각화 (옵션), 나중에 뺄 것
            cv2.drawChessboardCorners(img, (cols, rows), corners, corners_found) # 코너를 빨간점으로 표시
            cv2.imshow('Detected Corners', img) # 코너 검출여부 확인용
            cv2.waitKey(100) # 100ms 대기기
        else:
            logging.warning(f"체스보드 코너 탐지 실패: {fname}")

    cv2.destroyAllWindows()

    if not objpoints:
        logging.error("코너가 감지된 이미지가 없습니다. 캘리브레이션 불가.")
        return None

    # 카메라 캘리브레이션 수행
    # 오차 수치, 카메라 내부 행렬, 카메라 왜곡 정보, 각 이미지에 대한 회전 벡터, 이동 벡터
    accuracy, camera_matrix, dist_coeffs, rvecs, tvecs = cv2.calibrateCamera(
        objpoints, imgpoints, gray.shape[::-1], None, None) # 실제 좌표와 이미지 좌표 비교

    # 저장 경로 생성
    os.makedirs(save_path, exist_ok=True)

    # YAML 형식으로 저장
    save_file = os.path.join(save_path, "calibration.yaml")
    fs = cv2.FileStorage(save_file, cv2.FILE_STORAGE_WRITE) # 쓰기모드
    fs.write("camera_matrix", camera_matrix) # 변수 이름(파일에 저장될 키)
    fs.write("dist_coeffs", dist_coeffs)
    fs.release() # 저장 완료 후 파일 닫기

    logging.info("캘리브레이션 데이터가 저장되었습니다.")

    return None

# setCalibrate()