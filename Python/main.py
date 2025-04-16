import cv2
from cameraPipeline import load_roi, load_perspective_points, camera_setting

def main():
    cap = cv2.VideoCapture(0)  # 0: 기본 카메라
    if not cap.isOpened():
        print("카메라를 열 수 없습니다.")
        return

    # 설정 파일 불러오기
    try:
        roi = load_roi()
        perspective_points = load_perspective_points()
    except Exception as e:
        print(f"[설정 로딩 실패] {e}")
        return

    while True:
        camstatus, frame = cap.read()
        if not camstatus:
            print("카메라 설정 적용을 위한 프레임을 가져올 수 없습니다.")
            break

        # ROI + 투시 적용
        result = camera_setting(frame, roi, perspective_points)

        # 결과 출력
        cv2.imshow("Transformed View", result)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
