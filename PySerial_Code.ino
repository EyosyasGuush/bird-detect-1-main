#include <Servo.h>

Servo servoX;
Servo servoY;
const int laserPin = 3; // Laser connected to digital pin 3

void setup() {
    Serial.begin(9600);
    servoX.attach(9); // Pin 9 for servo X
    servoY.attach(10); // Pin 10 for servo Y
    pinMode(laserPin, OUTPUT); // Set laser pin as output
}

void loop() {
    if (Serial.available() > 0) {
        String data = Serial.readStringUntil('\n');
        int firstComma = data.indexOf(',');
        int secondComma = data.indexOf(',', firstComma + 1);

        if (firstComma > 0 && secondComma > firstComma) {
            int angleX = data.substring(0, firstComma).toInt();
            int angleY = data.substring(firstComma + 1, secondComma).toInt();
            int laserState = data.substring(secondComma + 1).toInt();

            // Write angles to servos
            servoX.write(angleX);
            servoY.write(angleY);

            // Control laser based on laserState
            digitalWrite(laserPin, laserState);
        }
    }
}
