import cv2
import numpy as np

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # 画面に収まりやすいように取得画像を半分の大きさにリサイズする
    frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)

    # B, G, Rそれぞれの単色映像を作成する
    b_only = frame.copy()
    b_only[:,:,[1,2]] = 0 #GreenとRedを0にする

    g_only = frame.copy()
    g_only[:,:,[0,2]] = 0 #BとRを0にする

    r_only = frame.copy()
    r_only[:,:,[0,1]] = 0 # BとGを0にする

    # 横に連結(上段: 元画像とR、下段: GとB)
    top_row = cv2.hconcat([frame,r_only])
    bottom_row = cv2.hconcat([g_only, b_only])

    # 上段と下段を縦に連結して1つの画像にする
    combined = cv2.vconcat([top_row, bottom_row])

    # 1つのウィンドウで表示
    cv2.imshow("RGB Channels in 1 Window", combined)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()