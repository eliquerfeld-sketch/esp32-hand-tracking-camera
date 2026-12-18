import serial
import time


class ESP32Communication:

    def __init__(self, port, baudrate=115200):

        self.connection = serial.Serial(
            port,
            baudrate,
            timeout=1
        )

        time.sleep(2)

    def send_position(self, error_x, error_y):

        message = f"{error_x:.3f},{error_y:.3f}\n"

        self.connection.write(message.encode())

    def close(self):

        self.connection.close()