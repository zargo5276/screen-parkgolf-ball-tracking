import cv2
import numpy as np

# 원형 기반 공 탐지 함수 (HoughCircles)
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

# RGB 평균값 기반 범위 추출 함수
def get_rgb_range(bgr_img, center, size=10):
    x, y = center
    h, w = bgr_img.shape[:2]
    x1 = max(x - size, 0)
    x2 = min(x + size, w)
    y1 = max(y - size, 0)
    y2 = min(y + size, h)

    roi = bgr_img[y1:y2, x1:x2]
    b_vals, g_vals, r_vals = cv2.split(roi)
    b_avg, g_avg, r_avg = np.mean(b_vals), np.mean(g_vals), np.mean(r_vals)

    margin = 40  # 색상 여유 범위
    lower = np.array([max(b_avg - margin, 0), max(g_avg - margin, 0), max(r_avg - margin, 0)], dtype=np.uint8)
    upper = np.array([min(b_avg + margin, 255), min(g_avg + margin, 255), min(r_avg + margin, 255)], dtype=np.uint8)
    return lower, upper

# RGB 기반 색상 추적 공 탐지 함수
def detect_ball(bgr_img, rgb_range=None):
    if rgb_range is None:
        return None
    lower, upper = rgb_range
    mask = cv2.inRange(bgr_img, lower, upper)
    kernel = np.ones((3, 3), np.uint8)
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
