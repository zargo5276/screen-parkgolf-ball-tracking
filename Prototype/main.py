import cv2
import numpy as np
import os
import math

# 디렉토리 설정
base_dir = os.path.dirname(os.path.abspath(__file__))  # 현재 스크립트 위치 (Prototype 폴더)
video_path = os.path.join(base_dir, "video", "test_video_2.mp4")  # 절대 경로 변환,  새로운 테스트 영상 경로
result_dir = os.path.join(base_dir, "result")  # Prototype/result, 결과 파일 저장 폴더
capture_dir = os.path.join(base_dir, "capture")  # Prototype/capture, 캡처된 이미지 저장 폴더
os.makedirs(result_dir, exist_ok=True)
os.makedirs(capture_dir, exist_ok=True)

# 결과 파일 경로
result_file = os.path.join(result_dir, "trajectory_and_speed.txt")

# 비디오 파일 열기
cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print(f"Error: Could not open video file at {video_path}")
    exit()

trajectory = []  # 궤적 좌표 저장 리스트
frame_count = 0  # 프레임 카운트
fps = cap.get(cv2.CAP_PROP_FPS)  # 비디오 FPS
time_interval = 1 / fps  # 프레임 간 시간 간격

# 상태 변수
state = "stationary"
captured_frames = {"stationary": None, "moving": None, "tracking": None}

with open(result_file, "w") as file:
    file.write("Frame, X, Y, Speed (pixels/frame)\n")  # 헤더 추가

    while True:
        ret, frame = cap.read()
        if not ret:
            print("End of video or error reading frame.")
            break

        frame_count += 1

        # 원형 탐지: 흑백 변환 및 블러링
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (9, 9), 2)

        # 원 탐지 (HoughCircles)
        circles = cv2.HoughCircles(
            blurred,
            cv2.HOUGH_GRADIENT,
            dp=1.2,
            minDist=30,
            param1=50,
            param2=30,
            minRadius=10,
            maxRadius=50
        )

        current_position = None
        if circles is not None:
            circles = np.uint16(np.around(circles))
            for circle in circles[0, :]:
                x, y, radius = circle
                cv2.circle(frame, (x, y), radius, (0, 255, 0), 2)  # 원 표시
                current_position = (x, y)
                break

        # 궤적 및 속도 계산
        if current_position:
            trajectory.append(current_position)

            # 속도 계산
            if len(trajectory) > 1:
                prev_position = trajectory[-2]
                dx = current_position[0] - prev_position[0]
                dy = current_position[1] - prev_position[1]
                speed = math.sqrt(dx**2 + dy**2) / time_interval  # 속도 계산
            else:
                speed = 0.0  # 첫 번째 프레임 속도는 0

            # 결과 기록
            file.write(f"{frame_count}, {current_position[0]}, {current_position[1]}, {speed:.2f}\n")

            # 상태 전환 및 캡처 저장
            if state == "stationary" and len(trajectory) > 10:
                state = "moving"
                captured_frames["stationary"] = frame.copy()
                cv2.imwrite(os.path.join(capture_dir, "stationary_frame.jpg"), frame)

            elif state == "moving" and len(trajectory) > 20:
                state = "tracking"
                captured_frames["moving"] = frame.copy()
                cv2.imwrite(os.path.join(capture_dir, "moving_frame.jpg"), frame)

            elif state == "tracking" and len(trajectory) > 30:
                captured_frames["tracking"] = frame.copy()
                cv2.imwrite(os.path.join(capture_dir, "tracking_frame.jpg"), frame)

        # 궤적 그리기
        for i in range(1, len(trajectory)):
            cv2.line(frame, trajectory[i - 1], trajectory[i], (0, 0, 255), 2)

        # 결과 출력
        cv2.imshow("Trajectory and Speed", frame)

        if cv2.waitKey(30) & 0xFF == ord('q'):
            break

cap.release()
cv2.destroyAllWindows()

print(f"Trajectory and speed data saved to {result_file}")
