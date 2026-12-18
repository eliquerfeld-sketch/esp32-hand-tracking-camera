#include <Arduino.h>
#include <ESP32Servo.h>
#include <cmath>

Servo panServo;
Servo tiltServo;

// GPIO pins
const int PAN_PIN = 18;
const int TILT_PIN = 19;

// Starting positions
float panAngle = 70.0f;
float tiltAngle = 80.0f;

// Pan movement limits
const float PAN_MIN = 30.0f;
const float PAN_MAX = 150.0f;

// Tilt movement limits
const float TILT_MIN = 45.0f;
const float TILT_MAX = 135.0f;

// Servo directions
const int PAN_DIRECTION = -1;
const int TILT_DIRECTION = 1;

// Maximum speed in degrees per second
const float PAN_SPEED = 60.0f;
const float TILT_SPEED = 60.0f;

// Controller settings
const float DEAD_ZONE = 0.05f;
const float SMOOTHING = 0.25f;

// Tracking errors
float targetErrorX = 0.0f;
float targetErrorY = 0.0f;

float smoothErrorX = 0.0f;
float smoothErrorY = 0.0f;

// Timing
unsigned long lastUpdate = 0;
unsigned long lastReceived = 0;
unsigned long lastDebug = 0;

const unsigned long UPDATE_INTERVAL = 20;
const unsigned long SIGNAL_TIMEOUT = 300;
const unsigned long DEBUG_INTERVAL = 250;

String receivedData = "";

void receiveTrackingData() {

    while (Serial.available() > 0) {

        char incoming = Serial.read();

        if (incoming == '\n') {

            float x;
            float y;

            if (sscanf(
                receivedData.c_str(),
                "%f,%f",
                &x,
                &y
            ) == 2) {

                if (isfinite(x) && isfinite(y)) {

                    targetErrorX = constrain(x, -1.0f, 1.0f);
                    targetErrorY = constrain(y, -1.0f, 1.0f);

                    lastReceived = millis();
                }
            }

            receivedData = "";

        } else if (incoming != '\r') {

            if (receivedData.length() < 64) {
                receivedData += incoming;
            } else {
                receivedData = "";
            }
        }
    }
}

void updateServos(float dt) {

    // Stop when tracking data is lost
    if (millis() - lastReceived > SIGNAL_TIMEOUT ||
        (targetErrorX == 0.0f && targetErrorY == 0.0f)) {

        smoothErrorX = 0.0f;
        smoothErrorY = 0.0f;

        return;
    }

    // Smooth tracking errors
    smoothErrorX += SMOOTHING *
        (targetErrorX - smoothErrorX);

    smoothErrorY += SMOOTHING *
        (targetErrorY - smoothErrorY);

    // Horizontal movement
    if (fabs(smoothErrorX) > DEAD_ZONE) {

        panAngle += PAN_DIRECTION *
                    PAN_SPEED *
                    smoothErrorX *
                    dt;
    }

    // Vertical movement
    if (fabs(smoothErrorY) > DEAD_ZONE) {

        tiltAngle += TILT_DIRECTION *
                     TILT_SPEED *
                     smoothErrorY *
                     dt;
    }

    // Restrict movement
    panAngle = constrain(panAngle, PAN_MIN, PAN_MAX);
    tiltAngle = constrain(tiltAngle, TILT_MIN, TILT_MAX);

    // Update servos
    panServo.write(round(panAngle));
    tiltServo.write(round(tiltAngle));
}

void sendDebugData() {

    unsigned long now = millis();

    if (now - lastDebug >= DEBUG_INTERVAL) {

        Serial.print("ESP32 | X: ");
        Serial.print(targetErrorX, 3);

        Serial.print(" | Y: ");
        Serial.print(targetErrorY, 3);

        Serial.print(" | Pan: ");
        Serial.print(panAngle, 2);

        Serial.print(" | Tilt: ");
        Serial.print(tiltAngle, 2);

        Serial.print(" | Signal age: ");
        Serial.print(now - lastReceived);

        Serial.println(" ms");

        lastDebug = now;
    }
}

void setup() {

    Serial.begin(115200);

    panServo.setPeriodHertz(50);
    tiltServo.setPeriodHertz(50);

    panServo.attach(PAN_PIN);
    tiltServo.attach(TILT_PIN);

    panServo.write(90);
    tiltServo.write(90);

    lastUpdate = millis();

    Serial.println("ESP32 READY");
}

void loop() {

    receiveTrackingData();

    unsigned long now = millis();

    if (now - lastUpdate >= UPDATE_INTERVAL) {

        float dt = (now - lastUpdate) / 1000.0f;

        lastUpdate = now;

        updateServos(dt);
    }

    sendDebugData();
}