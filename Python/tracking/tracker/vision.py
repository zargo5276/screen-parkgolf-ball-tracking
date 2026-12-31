import cv2
import numpy as np

# 원형 기반 공 탐지 함수
def detect_ball_by_shape(gray_img):
    blur = cv2.GaussianBlur(gray_img, (5, 5), 1.5)
    circles = cv2.HoughCircles(
        blur,
        cv2.HOUGH_GRADIENT,
        dp=1.2,
        minDist=30,
        param1=100,
        param2=15,
        minRadius=8,
        maxRadius=40
    )
    if circles is not None:
        circles = np.uint16(np.around(circles))
        x, y, _ = circles[0][0]
        return (int(x), int(y))
    return None

# HSV 범위 추출 함수
def get_hsv_range(bgr_img, center, size=10):
    hsv_img = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2HSV)
    x, y = center
    h, w = hsv_img.shape[:2]
    x1 = max(x - size, 0)
    x2 = min(x + size, w)
    y1 = max(y - size, 0)
    y2 = min(y + size, h)

    roi = hsv_img[y1:y2, x1:x2]
    h_vals, s_vals, v_vals = cv2.split(roi)
    h_avg = np.mean(h_vals)
    s_avg = np.mean(s_vals)
    v_avg = np.mean(v_vals)

    h_margin, s_margin, v_margin = 10, 60, 60
    h_min = max(h_avg - h_margin, 0)
    h_max = min(h_avg + h_margin, 180)
    s_min = max(s_avg - s_margin, 0)
    s_max = min(s_avg + s_margin, 255)
    v_min = max(v_avg - v_margin, 0)
    v_max = min(v_avg + v_margin, 255)

    lower = np.array([h_min, s_min, v_min], dtype=np.uint8)
    upper = np.array([h_max, s_max, v_max], dtype=np.uint8)
    return lower, upper

# 색상 기반 공 탐지 함수
def detect_ball(bgr_img, hsv_range=None):
    hsv = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2HSV)
    if hsv_range is None:
        return None
    lower, upper = hsv_range
    mask = cv2.inRange(hsv, lower, upper)
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=2)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    best_center = None
    best_score = 0.0
    max_radius = 35
    min_radius = 10

    for contour in contours:
        area = cv2.contourArea(contour)
        if area < 50:
            continue
        (x, y), radius = cv2.minEnclosingCircle(contour)
        if not (min_radius <= radius <= max_radius):
            continue
        circle_area = np.pi * (radius ** 2)
        circularity = area / circle_area if circle_area > 0 else 0
        if circularity > 0.6 and circularity > best_score:
            best_score = circularity
            best_center = (int(x), int(y))
    return best_center

# 비교 테스트용 공 탐지 함수 (detect_ball_for13)
def detect_ball_for13(blur_img):
    circles = cv2.HoughCircles(
        blur_img,
        cv2.HOUGH_GRADIENT,
        dp=1.2,
        minDist=30,
        param1=100,
        param2=15,
        minRadius=8,
        maxRadius=40
    )
    if circles is not None:
        circles = np.uint16(np.around(circles))
        x, y, _ = circles[0][0]
        return (int(x), int(y))
    return None

def detect_ball_from_mask(mask):
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    min_radius = 5
    max_radius = 50
    min_circularity = 0.7
    best_center = None

    for contour in contours:
        ((x, y), radius) = cv2.minEnclosingCircle(contour)
        if radius < min_radius or radius > max_radius:
            continue
        area = cv2.contourArea(contour)
        perimeter = cv2.arcLength(contour, True)
        if perimeter == 0:
            continue
        circularity = 4 * np.pi * area / (perimeter * perimeter)
        if circularity > min_circularity:
            best_center = (int(x), int(y))

    return best_center

def detect_ball_from_mask2(bgr_img, hsv_range=None):
    if hsv_range is None:
        return None

    hsv = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2HSV)
    lower, upper = hsv_range
    mask = cv2.inRange(hsv, lower, upper)

    # 마스크 후처리
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    # 컨투어 기반 중심 검출
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    min_radius = 5
    max_radius = 50
    min_circularity = 0.7
    best_center = None

    for contour in contours:
        ((x, y), radius) = cv2.minEnclosingCircle(contour)
        if radius < min_radius or radius > max_radius:
            continue
        area = cv2.contourArea(contour)
        perimeter = cv2.arcLength(contour, True)
        if perimeter == 0:
            continue
        circularity = 4 * np.pi * area / (perimeter * perimeter)
        if circularity > min_circularity:
            best_center = (int(x), int(y))
            break  # 첫 번째로 유효한 중심을 바로 사용

    return best_center