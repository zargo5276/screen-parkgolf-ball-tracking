import cv2
import numpy as np
import os
import logging
import time
from collections import deque

from tracker.calibration import load_calibration, load_roi_and_perspective
from tracker.utils import (
    calc_distance,
    get_average_center,
    calc_angle_deg,
    get_direction_text,
    to_grayscale
)
from tracker.vision import (
    detect_ball_by_shape,
    detect_ball_from_mask,
    get_hsv_range
)

def tracking():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    roi, perspective_matrix = load_roi_and_perspective(base_dir)
    camera_matrix, dist_coeffs = load_calibration(base_dir)

    # 비디오 파일 열기
    video_path = os.path.join(base_dir, 'testvideo', '90.mp4')
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():  # 비디오 열기에 실패했는지 확인
        logging.error(f"[ERROR] 비디오 열기 실패: {video_path}")
        return

    # 로그 파일 설정
    log_dir = os.path.join(base_dir, 'log')
    log_file = os.path.join(log_dir, 'result.txt')
    os.makedirs(log_dir, exist_ok=True)

    logging.basicConfig(filename=log_file, level=logging.INFO,
                        format='%(message)s', encoding='utf-8')
    logging.info(f"\n\n=== Program started at {time.strftime('%Y-%m-%d %H:%M:%S')} ===")

    # 기본 설정 초기화
    fps = 120
    start_time = time.time()
    frame_counter = 0
    avg_fps = 0
    hsv_range = None
    initial_hsv_range_set = False

    # 상태 판별을 위한 임계값 설정
    ready_duration_sec = 1.0
    ready_tolerance = 10
    shot_threshold = 30
    frame_tolerance = int(fps * ready_duration_sec)

    # 추적 관련 변수 초기화
    recent_positions = deque(maxlen=frame_tolerance)
    state = "None"
    ready_center = None
    shot_center = None
    frame_count = 0
    ready_frame = 0
    shot_frame = 0
    result_log = []
    ball_center = None
    not_found_count = 0
    performance_times = []
    
    capture_dir = os.path.join(base_dir, 'capture')
    os.makedirs(capture_dir, exist_ok=True)
    last_combined = None

    # 비디오 프레임을 반복적으로 처리
    while True:
        frame_start = time.perf_counter()
        ret, frame = cap.read()
        if not ret:  # 프레임을 더 이상 읽을 수 없으면 종료
            logging.info("[INFO] 영상 종료됨. ESC 입력까지 화면 유지")
            break

        # 왜곡 보정 및 투시 변환 적용
        undistorted = cv2.undistort(frame, camera_matrix, dist_coeffs)
        warped = cv2.warpPerspective(undistorted, perspective_matrix, (roi[2], roi[3]))
        frame_count += 1

        # FPS 측정용 카운터
        frame_counter += 1
        elapsed = time.time() - start_time
        if elapsed >= 1.0:
            avg_fps = frame_counter / elapsed
            frame_counter = 0
            start_time = time.time()

        # 전처리: 그레이스케일 변환
        gray = to_grayscale(warped)
        mask_display = None

        # 공 탐지 방식 선택
        if not initial_hsv_range_set:
            temp_center = detect_ball_by_shape(gray)
            if temp_center is not None:
                hsv_range = get_hsv_range(warped, temp_center)
                initial_hsv_range_set = True
                logging.info(f"[초기 HSV 범위 설정 완료] 중심: {temp_center}, 범위: {hsv_range}")
            else:
                logging.warning(f"[Frame {frame_count}] 초기 HSV 범위 설정 실패: 공 중심 미검출")

        if hsv_range is not None:
            # HSV 변환 및 범위 설정
            hsv = cv2.cvtColor(warped, cv2.COLOR_BGR2HSV)
            lower, upper = hsv_range
            mask = cv2.inRange(hsv, lower, upper)

            # 마스크 후처리 (옵션)
            kernel = np.ones((5, 5), np.uint8)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

            # 시각화를 위한 흑백 마스크
            mask_display = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)

            # 여기서 공 중심 좌표 계산
            ball_center = detect_ball_from_mask(mask)
        else:
            ball_center = None
        
        frame_end = time.perf_counter()
        frame_time = frame_end - frame_start
        performance_times.append(frame_time)

        # 공이 감지된 경우 위치 저장 및 상태 판별
        if ball_center is not None:
            not_found_count = 0
            logging.info(f"[Frame {frame_count}] 현재 공 중심좌표: {ball_center}, 프레임 처리 시간: {frame_time:.4f} sec")
            recent_positions.append(ball_center)

            # 일정 프레임 수만큼 위치 데이터를 확보했을 때 평균 편차 계산
            if len(recent_positions) == frame_tolerance:
                avg_center = get_average_center(recent_positions)
                deviations = [calc_distance(p, avg_center) for p in recent_positions]
                avg_deviation = sum(deviations) / len(deviations)

                # 공이 정지 상태(Ready)로 판단되면 상태 변경
                if state == "None" and avg_deviation < ready_tolerance:
                    state = "Ready"
                    ready_center = avg_center
                    ready_frame = frame_count
                    logging.info(f"Ready 상태 진입: {ready_center} (Frame: {ready_frame})")

                # 공이 움직이기 시작한 경우 Shot 상태로 변경
                elif state == "Ready":
                    distance = calc_distance(ball_center, ready_center)
                    if distance > shot_threshold:
                        state = "Shot"
                        shot_frame = frame_count
                        logging.info(f"Shot 상태 진입 (Frame: {shot_frame})")
        else:
            # 공이 감지되지 않으면 카운트 증가 및 상태 전이 감지
            not_found_count += 1
            logging.info(f"[Frame {frame_count}] 공 미탐지, 프레임 처리 시간: {frame_time:.4f} sec")
            if state == "Shot" and not_found_count >= 3:
                state = "Shot2"
                if recent_positions:
                    shot_center = recent_positions[-1]
                logging.info("Shot2 상태 진입")

        # 디스플레이용 프레임 구성 및 시각화
        display = warped.copy()
        if ball_center is not None:
            cx, cy = ball_center
            cv2.putText(display, "Ball", (cx + 10, cy - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
            cv2.circle(display, (cx, cy), 5, (0, 0, 255), -1)

        filename = f"frame_{str(frame_count).zfill(5)}.png"
        save_path = os.path.join(capture_dir, filename)
        cv2.imwrite(save_path, display)

        # 오른쪽 패널에 텍스트 정보 출력
        panel_width = 350
        panel = np.ones((display.shape[0], panel_width, 3), dtype=np.uint8) * 255
        cv2.putText(panel, "Result", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2)
        cv2.putText(panel, f"Status: {state}", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
        cv2.putText(panel, f"FPS: {avg_fps:.2f}", (10, 105), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)

        if ready_center is not None:
            cv2.putText(panel, f"Ready : {ready_center}", (10, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
        if shot_center is not None:
            cv2.putText(panel, f"Shot  : {shot_center}", (10, 180), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
            distance_px = calc_distance(ready_center, shot_center)
            frame_diff = shot_frame - ready_frame
            time_sec = frame_diff / fps if fps > 0 else 0
            speed = distance_px / time_sec if time_sec > 0 else 0
            angle = calc_angle_deg(ready_center, shot_center)
            direction = get_direction_text(angle)
            cv2.putText(panel, f"Speed : {speed:.2f} px/secs", (10, 220), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
            cv2.putText(panel, f"Direction : {direction}", (10, 260), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)

        combined = np.hstack((display, panel))
        last_combined = combined.copy()
        cv2.imshow("Ball Tracking with Info", combined)

        if mask_display is not None:
            cv2.imshow("HSV Mask View", mask_display)

        # ESC 키 입력 또는 창 닫힘 시 종료
        key = cv2.waitKey(int(1000 / fps))
        if key == 27 or cv2.getWindowProperty("Ball Tracking with Info", cv2.WND_PROP_VISIBLE) < 1:
            break

    # 종료 후 마지막 프레임 유지
    while True:
        if last_combined is not None:
            cv2.imshow("Ball Tracking with Info", last_combined)
        key = cv2.waitKey(30)
        if key == 27 or cv2.getWindowProperty("Ball Tracking with Info", cv2.WND_PROP_VISIBLE) < 1:
            break

    # 최종 결과 계산 및 로그 저장
    if state == "Shot2" and ready_center and shot_center:
        distance_px = calc_distance(ready_center, shot_center)
        frame_diff = shot_frame - ready_frame
        time_sec = frame_diff / fps if fps > 0 else 0
        speed = distance_px / time_sec if time_sec > 0 else 0
        angle = calc_angle_deg(ready_center, shot_center)
        direction = get_direction_text(angle)

        result_log.append(f"\n[Final Result]")
        result_log.append(f"Ready Frame: {ready_frame}, Pos: {ready_center}")
        result_log.append(f"Shot  Frame: {shot_frame}, Pos: {shot_center}")
        result_log.append(f"Speed: {speed:.2f} pixels/sec")
        result_log.append(f"Direction: {direction} ({angle:.2f}°)")

        avg_perf = sum(performance_times) / len(performance_times)
        result_log.append(f"Average performance: {avg_perf:.4f} sec")
        result_log.append(f"=== Program ended at {time.strftime('%Y-%m-%d %H:%M:%S')} ===")

        for line in result_log:
            logging.info(line)

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    tracking()
