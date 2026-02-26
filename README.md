# Bird Detector with Bluetooth-Controlled Laser

This project captures video using an IP camera, detects birds using a pretrained YOLOv8 model, and controls servos/laser via Bluetooth to track and target detected birds. The system is built in Python with OpenCV, ultralytics YOLO, and pySerial. An Arduino sketch receives commands to move servos and toggle a laser.

## Features

- Real-time bird detection using YOLOv8 (`yolo11n.pt` model).
- Video capture from IP camera or local webcam.
- Bluetooth communication to Arduino for servo movement and laser control.
- Frame skipping to reduce processing load.
- Simple logging and visualization of detected objects.

## Repository Structure

```
bird_detect.py
bird_detectWithBT.py
bird_detectWithBTFinal.py
birddetection.ipynb
log.txt
PySerial_Code.ino
model/
    yolo11n.pt
source/
```

- `bird_detectWithBTFinal.py` – main script combining detection and Bluetooth controls.
- `bird_detectWithBT.py` – earlier version of the script.
- `bird_detect.py` – basic detection without Bluetooth.
- `PySerial_Code.ino` – Arduino code to control servos and laser via serial input.
- Notebooks provide exploration, training, or testing code.
- `model/` directory holds pretrained YOLO model weights.

## Prerequisites

- Python 3.8+ installed on Windows.
- pip packages:
  - opencv-python
  - ultralytics
  - numpy
  - pyserial
- Arduino Uno (or similar) with two servos and a laser module connected.
- Bluetooth serial module connected to the Arduino (e.g. HC-05, HC-06).
- IP camera streaming URL or USB webcam.

## Setup

1. **Clone the repository**

   ```bash
   git clone <repo-url>
   cd bird-detect-1-main
   ```

2. **Install Python dependencies**

   ```bash
   pip install -r requirements.txt
   ```

   *(Create `requirements.txt` if not present with necessary packages.)*

3. **Configure hardware**
   - Upload `PySerial_Code.ino` to Arduino.
   - Connect servos to pins 9 and 10, laser to pin 3.
   - Pair Bluetooth module and note the COM port (e.g., `COM8`).

4. **Adjust script parameters**
   - Set `bluetooth_port` in `bird_detectWithBTFinal.py` to match your system.
   - Change camera source URL or device index as needed.

## Usage

Run the main Python script:

```bash
python bird_detectWithBTFinal.py
```

Press `q` in the display window to quit the program.

## Arduino Sketch

The `PySerial_Code.ino` listens for comma-separated values `angleX,angleY,laserState` terminated by newline. It moves servos and toggles laser accordingly.

## Troubleshooting

- **Camera not accessible**: ensure the IP camera stream URL is correct or use a local webcam.
- **Serial port errors**: verify Bluetooth module is paired and the COM port is correct.
- **Model download issues**: ensure internet connectivity for the first run; weights are cached in `model/`.

## License

This project is released under the MIT License.

## Acknowledgements

- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics)
- OpenCV community

---

Feel free to modify and extend for additional object classes or more sophisticated tracking logic.
