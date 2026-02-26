import cv2
import datetime
import os
from ultralytics import YOLO
import pyfirmata2
import numpy as np
import time


# Loading pretrained YOLO model (will be downloaded on first run)
model = YOLO("model/yolo11n.pt")


cap = cv2.VideoCapture(0)
ws, hs = 1280, 720
cap.set(3, ws)
cap.set(4, hs)


port = "COM4"
board = pyfirmata2.Arduino(port)
servo_pinX = board.get_pin('d:9:s') # pin 9 Arduino
servo_pinY = board.get_pin('d:10:s') # pin 10 Arduino
board.digital[3].write(True)

# detector = FaceDetector()
servoPos = [90, 90] # initial servo position
servo_pinX.write(servoPos[0])
servo_pinY.write(servoPos[1])

# Only save an image on frame 0
frame_count = 0

if not cap.isOpened():
    print("Cannot open video stream")
    exit()

while True:
    success, frame = cap.read()

    if not success:
        print("No video frame available")
        break
    
    # Resize the frame
    # frame = cv2.resize(frame, (frame_width, frame_height))

    # Do prediction on image, with confidence greater than 80%
    detect_params = model.predict(source=[frame], conf=0.1, save=False)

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

        # If the class name contains the word 'bird', do something with the frame
        if 'bird' in class_name.lower():

            if frame_count == 0:
                current_time = datetime.datetime.now()
                filename = os.path.join("images", current_time.strftime("bird_%Y-%m-%d_%H-%M-%S-%f.jpg"))
                success = cv2.imwrite(filename, frame)

            if frame_count == 10:
                frame_count = 0
            else:
                frame_count += 1
            
            fx= (bb[0]+bb[2])//2
            fy= (bb[1]+bb[3])//2
            pos = [fx, fy]
            # Convert coordinate to servo degree with inversion for servo X
            servoX = 180 - np.interp(fx, [0, ws], [0, 180])  # Invert the X servo
            servoY = np.interp(fy, [0, hs], [0, 180])

            # Limit values to between 0 and 180
            servoX = max(0, min(180, servoX))
            servoY = max(0, min(180, servoY))

            servoPos[0] = servoX
            servoPos[1] = servoY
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
                class_name + " " + str(round(conf, 3)) + "%",
                (int(bb[0]), int(bb[1]) - 10),
                font,
                1,
                (255,255,255),
                2,
            )

    # Write the servo positions
    servo_pinX.write(servoPos[0])
    # time.sleep(0.10)  # Short delay to allow processing
    servo_pinY.write(servoPos[1])
    # time.sleep(0.10)  # Short delay to allow processing
    # Display the frame onscreen
    cv2.imshow("Object Detection", frame)

    # End program when q is pressed
    if cv2.waitKey(1) == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
