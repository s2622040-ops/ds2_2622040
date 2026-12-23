import cv2

cap = cv2.VideoCapture(0)

while True:
    # 1フレームずつ映像を読み込む
    ret, frame = cap.read()

    # カメラ読み込めない場合は処理を停止する
    if not ret:
        break

    # ディスプレイを表示させる
    cv2.imshow("Camera Test", frame)

    # "q"キーが押された時、処理を終了させる
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# カメラ機能を停止
cap.release()
# cv2が用意したディスプレイを停止
cv2.destroyAllWindows()