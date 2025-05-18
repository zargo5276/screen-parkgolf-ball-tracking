import cv2
import os
import time

### 전역 경로 설정
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
save_dir = os.path.join(base_dir, 'camSetting', 'calib_images')

### 카메라 번호 불러오기 함수
def get_camera_number():
    cam_config_path = os.path.join(base_dir, 'camSetting', 'connectedCam.txt')
    with open(cam_config_path, 'r') as f:
        num = int(f.readline().strip())
        return num

cam_num = get_camera_number()

### 저장 폴더 없으면 생성
if not os.path.exists(save_dir):
    os.makedirs(save_dir)

### 카메라 열기
cap = cv2.VideoCapture(cam_num)

if not cap.isOpened():
    print("[ERROR] 카메라를 열 수 없습니다.")
    exit()

print("▶ 캘리브레이션용 체스보드 캡처 시작")
print(" - 스페이스바: 캡처")
print(" - ESC: 종료")

img_count = 0

cv2.namedWindow('Calibration Capture (SPACE to Save, ESC to Exit)', cv2.WINDOW_NORMAL)
cv2.resizeWindow('Calibration Capture (SPACE to Save, ESC to Exit)', 960, 540)

while True:
    ret, frame = cap.read()
    if not ret:
        print("[ERROR] 프레임을 읽을 수 없습니다.")
        break

    cv2.imshow('Calibration Capture (SPACE to Save, ESC to Exit)', frame)

    key = cv2.waitKey(1)
    if key == 27:  # ESC 키
        break
    elif key == 32:  # 스페이스바
        filename = f"calib_{int(time.time())}.jpg"
        path = os.path.join(save_dir, filename)
        cv2.imwrite(path, frame)
        print(f" 저장 완료: {filename}")
        img_count += 1

cap.release()
cv2.destroyAllWindows()
print(f"\n 총 {img_count}장의 이미지가 저장되었습니다.")
