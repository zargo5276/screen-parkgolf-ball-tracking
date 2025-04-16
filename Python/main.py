import cv2
import logging
from cameraPipeline import (
    load_roi, 
    load_perspective_points, 
    load_calibration, 
    camera_setting
)

def main():
    # 로그 설정
    logging.basicConfig(
        filename='debug.log', # 로그 파일 이름
        level=logging.INFO, # 출력할 로그 레벨 (DEBUG, INFO, WARNING, ERROR)
        format='%(asctime)s - %(levelname)s - %(message)s' # 출력 포맷
    )

    logging.info("프로그램 시작")

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        logging.error("카메라를 열 수 없습니다.")
        print("카메라를 열 수 없습니다.")
        return

    # 설정값 불러오기
    try:
        roi = load_roi()
        logging.info(f"ROI 설정 불러오기 완료: {roi}")
        perspective_points = load_perspective_points()
        logging.info(f"Perspective 포인트 불러오기 완료: {perspective_points}")
        camera_matrix, dist_coeffs = load_calibration()
        logging.info("캘리브레이션 설정 불러오기 완료")
    except Exception as e:
        logging.error(f"[설정 로딩 실패] {e}")
        print(f"[설정 로딩 실패] {e}")
        return

    logging.info("카메라 스트리밍 시작")
    while True:
        camstatus, frame = cap.read()
        if not camstatus:
            logging.error("프레임을 가져올 수 없습니다.")
            print("카메라 설정 적용을 위한 프레임을 가져올 수 없습니다.")
            break

        # 설정 적용
        result = camera_setting(frame, roi, perspective_points, camera_matrix, dist_coeffs)

        cv2.imshow("Transformed View", result)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            logging.info("사용자 종료 요청(q)")
            break

    cap.release()
    cv2.destroyAllWindows()
    logging.info("카메라 및 윈도우 종료")

if __name__ == "__main__":
    main()
