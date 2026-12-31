import numpy as np
import math
import os

# 카메라 번호와 해상도 불러오기 함수
def load_camera_settings():
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    settings_path = os.path.join(base_dir, 'camSetting', 'connectedCam.txt')
    try:
        with open(settings_path, 'r') as f:
            lines = f.readlines()
            if len(lines) < 3:
                raise ValueError("connectedCam.txt에 필요한 정보가 부족합니다.")
            cam_index = int(lines[0].strip())
            width = int(lines[1].strip())
            height = int(lines[2].strip())
            return cam_index, width, height
    except Exception as e:
        print(f"[ERROR] 카메라 설정 파일 읽기 실패: {e}")
        return 0, 1920, 1080  # 기본값 반환


def to_grayscale(image):
    b, g, r = image[:, :, 0], image[:, :, 1], image[:, :, 2]
    gray = 0.114 * b + 0.587 * g + 0.299 * r
    return gray.astype(np.uint8)

def calc_distance(p1, p2):
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

def get_average_center(positions):
    xs, ys = zip(*positions)
    return (sum(xs) // len(xs), sum(ys) // len(ys))

def calc_angle_deg(p1, p2):
    dx = p2[0] - p1[0]
    dy = p1[1] - p2[1]
    angle_rad = math.atan2(dx, dy)
    return math.degrees(angle_rad)

def get_direction_text(angle):
    if -22.5 < angle <= 22.5:
        return "Left"
    elif 22.5 < angle <= 67.5:
        return "Forward-Left"
    elif 67.5 < angle <= 112.5:
        return "Forward"
    elif 112.5 < angle <= 157.5:
        return "Forward-Right"
    elif angle > 157.5 or angle <= -157.5:
        return "Right"
