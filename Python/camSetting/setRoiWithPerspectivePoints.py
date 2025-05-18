### => 구역 구분
# => 코드 주석

import cv2
import logging
import os
import numpy as np

###전역변수 선언
points = []     # 전역변수로 points list 선언

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # Python 폴더 절대 경로
result_file = os.path.join(base_dir, 'camSetResult', 'roiWithPerspective.txt')  # roiWithPerspective 결과 경로
log_file = os.path.join(base_dir, 'log', 'debug.log')                           # log 파일 경로
calib_path = os.path.join(base_dir, 'camSetResult')  # Calibration 적용을 위한 값 호출

logging.basicConfig(filename=log_file, level=logging.WARNING,                  # 로그 설정
                    format='%(asctime)s - %(levelname)s - %(filename)s - %(message)s')

# 마우스 클릭에 대한 동작 함수
def mouse_callback(event, x, y, flags, param):
    global points
    if event == cv2.EVENT_LBUTTONDOWN and len(points) < 4:
        points.append((x, y))

def get_camera_number():
    cam_config_path = os.path.join(base_dir, 'camSetting', 'connectedCam.txt')
    with open(cam_config_path, 'r') as f:
        num = int(f.readline().strip())
        return num

# 카메라 내부 행렬, 왜곡 계수 불러옴
def load_calibration():
    try:
        mtx = np.load(os.path.join(calib_path, 'camera_matrix.npy'))
        dist = np.load(os.path.join(calib_path, 'dist_coeffs.npy'))
        return mtx, dist
    except Exception as e:
        logging.error(f"[ERROR] 캘리브레이션 파일을 불러올 수 없습니다: {e}")
        exit()

# ROI 및 투시 변환 함수
def setROIWithPerspectivePoints():
    ###선언 구역
    global points
    
    camNum = get_camera_number()
    camera_matrix, dist_coeffs = load_calibration()

    ### 동작 구현
    cap = cv2.VideoCapture(camNum)
    if not cap.isOpened() :
        logging.error("Can't open the Camera.")
        exit()

    cv2.namedWindow("Select 4 Perspective Points", cv2.WINDOW_NORMAL)     # 창 띄우기
    cv2.setMouseCallback("Select 4 Perspective Points", mouse_callback)   # 마우스 입력 동작 선언

    matrix = None
    roi = None
    config_saved = False

    while True:
        status, frame = cap.read()
        if not status:
            logging.error("Can't open the Camera.")
            exit()
        
        undistorted = cv2.undistort(frame, camera_matrix, dist_coeffs) # 렌즈 왜곡 보정 적용

        temp = undistorted.copy()
        
        if len(points) < 4:
            for num, pt in enumerate(points):   # enumerate 는 리스트의 인덱스 넘버와 함께 불러오기기
                cv2.circle(temp, pt, 5, (0, 255, 0), -1)
                cv2.putText(temp, str(num+1), (pt[0]+10, pt[1]),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            cv2.imshow("Select 4 Perspective Points", temp)

        else:
            if not config_saved:
                # 파일 저장
                with open(result_file, 'w') as f:
                    for pt in points:
                        f.write(f"{pt[0]} {pt[1]}\n")
                
                # ROI 계산
                x_min = min(p[0] for p in points)
                y_min = min(p[1] for p in points)
                x_max = max(p[0] for p in points)
                y_max = max(p[1] for p in points)
                roi = (x_min, y_min, x_max - x_min, y_max - y_min)

                # 투시변환 계산
                src_pts = np.float32(points)
                dst_pts = np.float32([
                    [0, 0],
                    [roi[2], 0],
                    [0, roi[3]],
                    [roi[2], roi[3]]
                ])
                matrix = cv2.getPerspectiveTransform(src_pts, dst_pts) # cv2.getPerspectiveTransform(src_pts, dst_pts) 함수 내부 수식 이해 X
                config_saved = True
            
            # 투시변환 + ROI 적용 및 결과 표시
            warped = cv2.warpPerspective(undistorted, matrix, (roi[2], roi[3])) # cv2.warpPerspective(undistorted, matrix, (roi[2], roi[3])) 함수 내부 수식 이해 X
            cv2.putText(warped, "Completed! Hit the 'ESC' for exit or 'R' for reset.", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            cv2.imshow("Select 4 Perspective Points", warped)

        ### 입력 대기 설정 구역
        key = cv2.waitKey(1) & 0xFF
        
        if key == 27:                # 27은 ESC
            break
        elif key == ord('r'):        # 'r' 누르면 points 초기화
            points.clear()
            config_saved = False
            matrix = None
            roi = None
    
    ### 초기화 구역
    cap.release()               # 카메라 종료 및 메모리 초기화
    cv2.destroyAllWindows()     # 화면 종료
    
    return None

### 테스트 구역
setROIWithPerspectivePoints()