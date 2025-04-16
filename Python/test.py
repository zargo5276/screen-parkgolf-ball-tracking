import cv2
cap = cv2.VideoCapture(0)
ret, frame = cap.read()
roi = cv2.selectROI("select ROI", frame, False, False)
print(roi)