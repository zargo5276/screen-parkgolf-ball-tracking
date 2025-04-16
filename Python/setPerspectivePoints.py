# 투시 변환
# 캘리브레이션 : 카메라 왜곡 현상 해결 > 어안렌즈 평면화
# 투시변환 : 정면으로 본 것 처럼 만듬
# 카메라 전처리 작업, 캘리브레이션과 별개로 이것도 필요해서 함.

import cv2
import logging
import os
import connectedCam

points = []

# ROI 로딩
def load_roi(filename='roi_config.txt'):
    try:
        with open(filename, 'r') as f:
            x, y, w, h = map(int, f.readline().split())
        return x, y, w, h
    except Exception as e: # 해당부분 쳐낼수있으면 쳐내기
        print(f"ROI 설정 파일을 불러오는 데 실패했습니다: {e}")
        return None

def mouse_callback(event, x, y, flags, param):
    global points
    if event == cv2.EVENT_LBUTTONDOWN: # 마우스 좌클릭을 포인트로 찍겠다.
        if len(points) < 4: # 점이 0~3, 4개
            points.append((x, y)) # 클릭한 좌표 (x, y)를 튜플 형태로 points 리스트에 추가
            print(f"Point {len(points)}: ({x}, {y})") # 리스트에 저장된 점의 개수와 좌표값을 출력 디버그

def setPerspectivePoints():

    global points
    # Connect to Cam Number
    # 0 = built in cam, 1 or 2 = connected cam
    camNum = connectedCam.setCamNum()
    config_file = 'perspective_config.txt'
    roi_file = 'roi_config.txt'

    # Log Settings
    logging.basicConfig(filename='debug.log', level=logging.INFO,
                        format='%(asctime)s - %(levelname)s - %(message)s')
    
    # ROI 좌표 불러오기
    roi = load_roi(roi_file)
    if roi is None:
        logging.error("ROI 설정을 불러오지 못했습니다.")
        return

    x, y, w, h = roi

    # activate cam
    cap = cv2.VideoCapture(camNum)

    # debug
    if not cap.isOpened():
        logging.error("카메라를 열 수 없습니다. 장치가 연결되어 있는지 확인하세요.")
        return

    camstatus, frame = cap.read()
    if not camstatus:
        logging.error("PerspectivePoints을 위한 프레임을 가져올 수 없습니다.")
        cap.release()
        return

    roi_frame = frame[y:y+h, x:x+w]

    cv2.namedWindow("Select Perspective Points") # 창 이름
    cv2.setMouseCallback("Select Perspective Points", mouse_callback) # 창 이름, 마우스 이벤트

    while len(points) < 4: # 점 4개를 찍음
        temp = roi_frame.copy() # ROI 프레임을 복사하여 temp라는 변수에 저장. 
        # 복사본을 갱신하며 화면에 점과 텍스트 표시
        for idx, coordinate in enumerate(points): # idx: 인덱스번호, coordinate: x, y 좌표값
            
            # 중심 점 찍기
            cv2.circle(temp, coordinate, 5, (0, 255, 0), -1) # 프레임 복사본, 원 중심좌표, 원 반지름, BGR, 채워진 원
            
            # putText
            cv2.putText(temp, str(idx+1), (coordinate[0]+10, coordinate[1]), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1) 
        
        cv2.imshow("Select Perspective Points", temp) # temp 이미지 출력

        if cv2.waitKey(1) & 0xFF == ord('q'):
            logging.warning("사용자에 의해 Perspective 설정이 취소되었습니다.")
            cap.release()
            cv2.destroyAllWindows()
            return

    # 선택된 4개 포인트 저장
    with open(config_file, 'w') as f: # 
        for coordinate in points:
            f.write(f"{coordinate[0]} {coordinate[1]}\n")

    print("Perspective Points 저장 완료!")

    cap.release()
    cv2.destroyAllWindows()
    return points  # 나중에 바로 사용할 수 있도록 리턴도 가능

setPerspectivePoints()