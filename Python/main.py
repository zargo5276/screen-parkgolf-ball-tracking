# 현재 설정은 이미 roi 저장된 값이 있으면 새로 설정 하지 않고 바로 불러오는 세팅
# 이미 ROI 값이 있어도 그 상태 그대로 다시 설정 하는 화면을 만들 수 있도록 해야 됨

import cv2
import logging
import os
import connectedCam

# Connect to Cam Number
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
    with open(config_file, 'r') as config_f:
        line = config_f.readline()
        x, y, w, h = map(int, line.strip.split())
else:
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

# Is loop for read frame
while True:
    # cv2.read() is read camstatus(True or False), frame from cammera
    camstatus, frame = cap.read()
    
    # debug
    if camstatus == False:
        logging.error("호출 중 카메라가 분리되었습니다.")
        break
    
    roi_frame = frame[y : y + h, x : x + w]

    # Show up the frame
    cv2.imshow('camera', roi_frame)

    # Break the loop when hit the ESC.
    if cv2.waitKey(1) & 0xff == 27:
        break

# Release resources
cap.release() # camera use release
cv2.destroyAllWindows() # cv2 window release
