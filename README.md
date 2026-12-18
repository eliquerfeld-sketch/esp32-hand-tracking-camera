# AI-Powered ESP32 Hand-Tracking Camera

A real-time robotic pan-tilt camera that uses computer vision and machine learning to detect and follow human hand movements.

## Overview

This project integrates artificial intelligence, computer vision, embedded systems and robotics to create an automated hand-tracking camera capable of operating at approximately 30 frames per second.

## Features

- Real-time hand detection using Google MediaPipe
- Computer vision processing using OpenCV
- Two-axis pan-tilt servo control
- Python-to-ESP32 serial communication
- Normalized hand-position coordinates
- Configurable servo movement limits
- External servo power supply

## Technologies

| Technology | Purpose |
|---|---|
| Python | Computer vision and coordinate processing |
| C++ | Embedded firmware |
| MediaPipe | AI-powered hand tracking |
| OpenCV | Real-time video processing |
| ESP32 | Microcontroller |
| PlatformIO | Firmware development |
| PySerial | Serial communication |

## System Architecture

The camera captures video, which is processed by MediaPipe to identify hand landmarks. Python calculates the hand's position and transmits normalized coordinates to the ESP32. The ESP32 adjusts the pan and tilt servos to follow the detected hand.

## Hardware

- ESP32 microcontroller
- USB camera
- Two servo motors
- Pan-tilt mounting bracket
- External battery supply
- Breadboard and jumper wires

## Future Development

- Wireless communication
- Integration with a two-wheel mobile robotic platform
- Autonomous movement
- Improved tracking and motion control

## Author

Eli Querfeld

## Installation and Usage

### Python Setup

Install the required dependencies:

```bash
cd python
pip install -r requirements.txt
```

Download the Hand Landmarker model from the [official MediaPipe documentation](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) and place `hand_landmarker.task` inside the Python directory.

Update the serial port in `camera.py` to match your ESP32 connection.

Run the tracking application:

```bash
python camera.py
```

Press Q to exit.

The current camera configuration is designed for macOS.

### ESP32 Firmware

Open the `firmware` directory as a PlatformIO project and upload the firmware to the ESP32.

### Hardware Configuration

| Component | Configuration |
|---|---|
| Pan servo | GPIO 18 |
| Tilt servo | GPIO 19 |
| Serial baud rate | 115200 |
| Servo PWM frequency | 50 Hz |

Power the servos using a suitable external power supply and connect its ground to the ESP32 ground.

### Motion Control

The firmware implements proportional velocity control, exponential smoothing, configurable movement limits, a dead zone, and a communication timeout to prevent continued tracking movement when serial data is lost.


