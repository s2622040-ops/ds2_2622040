import cv2

cap = cv2.VideoCapture(0)

while True:
    ret,frame = cap.read()

    if not ret:
        break

    frame = cv2.GaussianBlur(frame, (5,5),0)
    frame = cv2.Canny(frame,50,150)

    cv2.imshow("Camera Test",frame)

    if cv2.waitKey(0) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()