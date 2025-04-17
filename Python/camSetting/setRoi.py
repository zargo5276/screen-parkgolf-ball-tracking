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
    logging.basicConfig(filename='debug.log', level = logging.INFO, # 로그 레벨 INFO 이상의 로그 출력을 debug.log에 저장
                        format = '%(asctime)s - %(levelname)s - %(message)s') # 기록 시간 - 심각도 수준 - 메시지 내용

    # activate cam
    cap = cv2.VideoCapture(camNum) # 카메라 활성화, 메모리에 올림, 카메라 켜는 건 아님.

    # debug
    if not cap.isOpened():
        logging.error("카메라를 열 수 없습니다. 장치가 연결되어 있는지 확인하세요.")
        exit()

    # ROI Setting
    if os.path.exists(config_file):
        camstatus, frame = cap.read() # camstatus : bool
        if camstatus:
            roi = cv2.selectROI("select ROI", frame, False, False) # frame : 이미지를 프레임단위로 가져옴
                                                                # > 이미지가 영상처럼 보이게 됨.
            cv2.destroyWindow("select ROI")
            x, y, w, h = roi
            # ROI 설정 후 종료
            # 실제 프로그램에서는 설정 후 저장이 필요함. 저장을 할 지 말지 사용자 설정이 필요.

            with open(config_file, 'w') as config_f:
                config_f.write(f"{x} {y} {w} {h}")
        else:
            logging.error("ROI 선택을 위한 프레임을 불러 올 수 없습니다.")
            cap.release()
            exit()

    # Release resources
    cap.release() # camera use release
    cv2.destroyAllWindows() # cv2 window release
    # Rem을 다 꺼줌. 필요한 두 줄
    return None
    # Return 값은 없지만 명시는 하기로 함.

# setRoi()