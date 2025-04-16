import cv2

def loadCalibration(path='calibration_data/calibration.yaml'):
    fs = cv2.FileStorage(path, cv2.FILE_STORAGE_READ) # 읽기모드
    camera_matrix = fs.getNode("camera_matrix").mat() # 해당되는 키를 가진 데이터 노드를 찾음.
    dist_coeffs = fs.getNode("dist_coeffs").mat() 
    fs.release() # 파일 닫음
    return camera_matrix, dist_coeffs
