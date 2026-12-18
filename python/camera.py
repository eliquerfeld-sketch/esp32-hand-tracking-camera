import cv2
import mediapipe as mp
import time

from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from communication import ESP32Communication

# Connect to ESP32
esp32 = ESP32Communication("/dev/cu.usbserial-0001")

# Serial receive buffer
serial_buffer = bytearray()

# Configure MediaPipe
options = vision.HandLandmarkerOptions(
    base_options=python.BaseOptions(
        model_asset_path="hand_landmarker.task"
    ),
    running_mode=vision.RunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.5,
    min_hand_presence_confidence=0.5,
    min_tracking_confidence=0.5
)

detector = vision.HandLandmarker.create_from_options(options)

# Initialize camera
camera = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)

camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

cv2.namedWindow(
    "Robot Hand Tracking",
    cv2.WINDOW_NORMAL
)

cv2.resizeWindow(
    "Robot Hand Tracking",
    1280,
    960
)

# FPS calculation
previous_time = time.monotonic()
fps = 0.0

# Debug timing
last_debug = 0.0

try:

    if not camera.isOpened():
        raise RuntimeError("Could not open camera.")

    while True:

        ret, frame = camera.read()

        if not ret:
            break

        # Rotate camera image
        frame = cv2.rotate(frame, cv2.ROTATE_180)

        # Handle grayscale camera
        if len(frame.shape) == 2:

            frame = cv2.cvtColor(
                frame,
                cv2.COLOR_GRAY2BGR
            )

        # Convert image for MediaPipe
        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        timestamp = time.monotonic_ns() // 1_000_000

        result = detector.detect_for_video(
            image,
            timestamp
        )

        height, width = frame.shape[:2]

        frame_center_x = width // 2
        frame_center_y = height // 2

        # Default to no movement
        error_x = 0.0
        error_y = 0.0

        if result.hand_landmarks:

            hand = result.hand_landmarks[0]

            # Calculate palm center
            palm_indices = [0, 5, 9, 13, 17]

            palm_x = sum(
                hand[i].x for i in palm_indices
            ) / len(palm_indices)

            palm_y = sum(
                hand[i].y for i in palm_indices
            ) / len(palm_indices)

            # Normalized tracking errors
            error_x = (palm_x - 0.5) * 2.0
            error_y = (palm_y - 0.5) * 2.0

            error_x = max(-1.0, min(1.0, error_x))
            error_y = max(-1.0, min(1.0, error_y))

            # Convert palm center to pixels
            center_x = int(palm_x * width)
            center_y = int(palm_y * height)

            # Draw hand landmarks
            for landmark in hand:

                x = int(landmark.x * width)
                y = int(landmark.y * height)

                cv2.circle(
                    frame,
                    (x, y),
                    4,
                    (0, 255, 0),
                    -1
                )

            # Draw palm center
            cv2.circle(
                frame,
                (center_x, center_y),
                8,
                (0, 0, 255),
                -1
            )

            # Draw tracking error line
            cv2.line(
                frame,
                (frame_center_x, frame_center_y),
                (center_x, center_y),
                (0, 255, 255),
                2
            )

            status = "TRACKING"

        else:

            status = "SEARCHING"

        # Send tracking errors every frame
        esp32.send_position(error_x, error_y)

        # Read ESP32 debug messages without waiting
        available = esp32.connection.in_waiting

        if available:

            serial_buffer.extend(
                esp32.connection.read(available)
            )

        while b"\n" in serial_buffer:

            line, _, remaining = serial_buffer.partition(b"\n")

            serial_buffer = bytearray(remaining)

            message = line.decode(
                errors="replace"
            ).strip()

            if message:
                print(message)

        # Calculate FPS
        now = time.monotonic()

        elapsed = now - previous_time

        if elapsed > 0:

            current_fps = 1.0 / elapsed

            fps = 0.9 * fps + 0.1 * current_fps

        previous_time = now

        # Print Python debugging information
        if now - last_debug >= 0.25:

            print(
                f"PYTHON | X: {error_x:+.3f} | "
                f"Y: {error_y:+.3f} | "
                f"FPS: {fps:.1f}"
            )

            last_debug = now

        # Draw camera center
        cv2.drawMarker(
            frame,
            (frame_center_x, frame_center_y),
            (255, 255, 255),
            cv2.MARKER_CROSS,
            20,
            2
        )

        # Display tracking status
        cv2.putText(
            frame,
            status,
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        # Display tracking errors
        cv2.putText(
            frame,
            f"X: {error_x:+.2f} Y: {error_y:+.2f}",
            (10, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        # Display FPS
        cv2.putText(
            frame,
            f"FPS: {fps:.1f}",
            (10, 90),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        display_frame = cv2.resize(
            frame,
            (1280, 960),
            interpolation=cv2.INTER_LINEAR
        )

        cv2.imshow("Robot Hand Tracking", display_frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:

    try:
        esp32.send_position(0, 0)

    finally:
        esp32.close()
        camera.release()
        detector.close()
        cv2.destroyAllWindows()