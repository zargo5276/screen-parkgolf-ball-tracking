# 이후 수정
# 이전 설정을 화면에 표기
# 리셋 혹은 초기화 버튼 추가
# Enter 누르는 안내 텍스트 추가
# txt에 저장되는 값 정확하게 명시
# roi 값을 매번 txt에서 읽어오는게 효율적? vs main 변수에 한번 불러 와서 저장 해놓고 변수로 사용

import cv2
import logging
import os
import connectedCam

def setRoi():
    # Connect to Cam Number
    # 0 = built in cam, 1 or 2 = connected cam
    camNum = connectedCam.setCamNum()

    # save file address about setting info
    config_file = 'roi_config.txt'

    # Log Settings
    logging.basicConfig(filename='debug.log', level = logging.INFO,
                        format = '%(asctime)s - %(levelname)s - %(message)s')

    # activate cam
    cap = cv2.VideoCapture(camNum) 

    # debug
    if not cap.isOpened():
        logging.error("카메라를 열 수 없습니다. 장치가 연결되어 있는지 확인하세요.")
        exit()

    # ROI Setting
    if os.path.exists(config_file):
        camstatus, frame = cap.read()
        if camstatus:
            roi = cv2.selectROI("select ROI", frame, False, False)
            cv2.destroyWindow("select ROI")
            x, y, w, h = roi

            with open(config_file, 'w') as config_f:
                config_f.write(f"{x} {y} {w} {h}")
        else:
            logging.error("ROI 선택을 위한 프레임을 불러 올 수 없습니다.")
            cap.release()
            exit()

    # Release resources
    cap.release() # camera use release
    cv2.destroyAllWindows() # cv2 window release

    return None