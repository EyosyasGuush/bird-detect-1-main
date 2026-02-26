import cv2
import datetime
import os
from ultralytics import YOLO
import serial
import numpy as np

# Loading pretrained YOLO model (will be downloaded on first run)
model = YOLO("model/yolo11n.pt")

# Capture video from IP camera
cap = cv2.VideoCapture("https://192.168.43.1:8080/video")
# cap = cv2.VideoCapture(0)  # For local webcam
ws, hs = 640, 480
cap.set(3, ws)
cap.set(4, hs)

if not cap.isOpened():
    print("Couldn't Access Camera!!!")
    exit()

# Replace with the correct port for your Bluetooth module
bluetooth_port = 'COM8'
baud_rate = 9600
bluetooth = serial.Serial(bluetooth_port, baud_rate)
servoPos = [90, 90]  # initial servo position

prev_servoX = servoPos[0]
prev_servoY = servoPos[1]
frame_count = 0
frame_skip = 30

try:
    while True:
        success, frame = cap.read()

        if not success:
            print("No video frame available")
            break
        # Skip frames to reduce processing load
        if frame_count % frame_skip == 0:
            detect_params = model.predict(source=[frame], conf=0.3, save=False)

        frame_count+=1

        DP = detect_params[0].numpy()

        if len(DP) != 0:
            for i in range(len(detect_params[0])):
                boxes = detect_params[0].boxes
                box = boxes[i]
                clsID = box.cls.numpy()[0]
                conf = box.conf.numpy()[0]
                bb = box.xyxy.numpy()[0]
                c = box.cls
                # Name of object detected (e.g. 'bird')
                class_name = model.names[int(c)]

                if 'bird' in class_name.lower():
                    fx = (bb[0] + bb[2]) // 2
                    fy = (bb[1] + bb[3]) // 2
                    pos = [fx, fy]
                    # Convert coordinate to servo degree with inversion for servo X
                    servoX = 180 - np.interp(fx, [0, ws], [45, 135])  # Invert the X servo
                    servoY = np.interp(fy, [0, hs], [30, 150])

                    # Limit values to between 0 and 180
                    servoX = max(0, min(180, servoX))
                    servoY = max(0, min(180, servoY))

                    # Laser ON when target detected
                    laser_state = 1

                    # Send data only if position changed significantly
                    if abs(servoX - prev_servoX) > 5 or abs(servoY - prev_servoY) > 5:
                        data = f'{int(servoX)},{int(servoY)},{laser_state}\n'
                        bluetooth.write(data.encode())
                        prev_servoX = servoX
                        prev_servoY = servoY
                        # file = open("log.txt","a")
                        # file.write(f"Servo X position : {str(servoX)}\n")
                        # file.write(f"Servo Y position : {str(servoY)}\n")

                    # Draw green rectangle around the object
                    cv2.rectangle(
                        frame,
                        (int(bb[0]), int(bb[1])),
                        (int(bb[2]), int(bb[3])),
                        (0, 255, 0),
                        3,
                    )
                    # Add some text labelling to the rectangle
                    font = cv2.FONT_HERSHEY_SIMPLEX
                    cv2.putText(
                        frame,
                        class_name + " " + str(round(round(conf, 3)*100)) + "%",
                        (int(bb[0]), int(bb[1]) - 10),
                        font,
                        1,
                        (255, 255, 255),
                        2,
                    )

                else:
                    # Laser OFF when no target detected
                    laser_state = 0
                    data = f'{int(servoPos[0])},{int(servoPos[1])},{laser_state}\n'

                    # Ensure servoX and servoY are defined before comparison
                    if 'servoX' in locals() and 'servoY' in locals():
                        if abs(servoX - prev_servoX) > 5 or abs(servoY - prev_servoY) > 5:
                            data = f'{int(servoPos[0])},{int(servoPos[1])},{laser_state}\n'
                            prev_servoX = servoPos[0]
                            prev_servoY = servoPos[1]
                            
                    bluetooth.write(data.encode())

        # # Display servo position on screen
        # cv2.putText(frame, f'Servo X: {int(servoPos[0])} deg', (50, 50), cv2.FONT_HERSHEY_PLAIN, 2, (255, 0, 0), 2)
        # cv2.putText(frame, f'Servo Y: {int(servoPos[1])} deg', (50, 100), cv2.FONT_HERSHEY_PLAIN, 2, (255, 0, 0), 2)
        
        cv2.imshow("Image", frame)
        if cv2.waitKey(1) == ord('q'):
            # laser_state = 0
            # servoPos[0]= 90
            # servoPos[1]= 90
            # data = f'{int(servoPos[0])},{int(servoPos[1])},{laser_state}\n'
            # bluetooth.write(data.encode())
            break

except Exception as e:
    print(f"Error: {e}")
# finally:
#     laser_state = 0
#     servoPos[0]= 90
#     servoPos[1]= 90
#     data = f'{int(servoPos[0])},{int(servoPos[1])},{laser_state}\n'
#     bluetooth.write(data.encode())
    bluetooth.close()
    cap.release()
    cv2.destroyAllWindows()