import sys
import random
from datetime import datetime

from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QGridLayout,
    QGroupBox, QTextEdit, QFrame
)

from LocalQueueTest import q
def process_queue():
    while not q.empty():
        val = q.get()
        print("GUI got:", val)

# -----------------------------
# LED helper
# -----------------------------
def make_led_widget(on: bool) -> QFrame:
    led = QFrame()
    led.setFixedSize(18, 18)
    color = "green" if on else "red"
    led.setStyleSheet(f"background:{color}; border-radius:9px;")
    return led


def set_led(led: QFrame, on: bool):
    color = "green" if on else "red"
    led.setStyleSheet(f"background:{color}; border-radius:9px;")


# -----------------------------
# Main Dashboard
# -----------------------------
class Dashboard(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Rocket Ground Station")
        self.resize(1200, 750)

        # DarK Navy BACKGROUND
        self.setStyleSheet("background-color: #0b1c2d;")

        # =============================
        # Main 2x2 layout
        # =============================
        grid = QGridLayout()
        grid.setContentsMargins(12, 12, 12, 12)
        grid.setSpacing(12)

        self.map_box = self.build_map_box()
        self.gps_box = self.build_gps_box()
        self.telemetry_box = self.build_telemetry_box()
        self.commands_box = self.build_commands_box()

        grid.addWidget(self.map_box, 0, 0)
        grid.addWidget(self.gps_box, 1, 0)
        grid.addWidget(self.telemetry_box, 0, 1)
        grid.addWidget(self.commands_box, 1, 1)

        grid.setColumnStretch(0, 3)
        grid.setColumnStretch(1, 2)
        grid.setRowStretch(0, 3)
        grid.setRowStretch(1, 2)

        self.setLayout(grid)

        # =============================
        # Fake telemetry timer
        # =============================
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_fake_data)
        self.timer.start(200)

        """Queue test stuff"""
        self.LocalQueueTest = QTimer(self)
        self.LocalQueueTest.timeout.connect(process_queue)
        self.LocalQueueTest.start(100)  # check every 100 ms

    # ------------------------------------------------
    # MAP
    # ------------------------------------------------
    def build_map_box(self):
        box = QGroupBox("Map")
        layout = QVBoxLayout()

        self.map_label = QLabel("MAP PLACEHOLDER")
        self.map_label.setAlignment(Qt.AlignCenter)
        self.map_label.setStyleSheet(
            "border:2px dashed #4fa3ff; border-radius:10px;"
        )

        layout.addWidget(self.map_label)
        box.setLayout(layout)
        return box

    # ------------------------------------------------
    # GPS / CONFIG
    # ------------------------------------------------
    def build_gps_box(self):
        box = QGroupBox("GPS / API Info")
        layout = QVBoxLayout()

        self.gps_label = QLabel("GPS: -- , --")
        self.api_label = QLabel("XBee: not connected")

        layout.addWidget(self.gps_label)
        layout.addWidget(self.api_label)
        layout.addStretch()

        box.setLayout(layout)
        return box

    # ------------------------------------------------
    # TELEMETRY
    # ------------------------------------------------
    def build_telemetry_box(self):
        box = QGroupBox("Telemetry + Status")
        layout = QVBoxLayout()

        self.alt_label = QLabel("Altitude: -- m")
        self.vel_label = QLabel("Velocity: -- m/s")
        self.acc_label = QLabel("Accel: -- -- -- g")

        layout.addWidget(self.alt_label)
        layout.addWidget(self.vel_label)
        layout.addWidget(self.acc_label)

        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        layout.addWidget(line)

        self.pyro_led = make_led_widget(False)
        self.fc_led = make_led_widget(False)

        pyro_row = QHBoxLayout()
        pyro_row.addWidget(QLabel("Pyro:"))
        pyro_row.addWidget(self.pyro_led)
        pyro_row.addStretch()

        fc_row = QHBoxLayout()
        fc_row.addWidget(QLabel("Flight Computer:"))
        fc_row.addWidget(self.fc_led)
        fc_row.addStretch()

        layout.addLayout(pyro_row)
        layout.addLayout(fc_row)
        layout.addStretch()

        box.setLayout(layout)
        return box

    # ------------------------------------------------
    # COMMANDS
    # ------------------------------------------------
    def build_commands_box(self):
        box = QGroupBox("Commands")
        layout = QVBoxLayout()

        self.cmd_history = QTextEdit()
        self.cmd_history.setReadOnly(True)
        self.cmd_history.setPlaceholderText("Command history...")
        self.cmd_history.setMinimumHeight(160)

        self.cmd_input = QLineEdit()
        self.cmd_input.setPlaceholderText("Type command...")
        self.cmd_input.returnPressed.connect(self.send_command)

        send_btn = QPushButton("Send")
        send_btn.clicked.connect(self.send_command)

        input_row = QHBoxLayout()
        input_row.addWidget(self.cmd_input)
        input_row.addWidget(send_btn)

        # quick buttons
        grid = QGridLayout()
        for i, cmd in enumerate(["ARM", "RESET", "STATUS", "ABORT"]):
            btn = QPushButton(cmd)
            btn.setMinimumHeight(45)
            btn.clicked.connect(lambda _, c=cmd: self.send_button(c))
            grid.addWidget(btn, i // 2, i % 2)

        layout.addWidget(self.cmd_history)
        layout.addLayout(input_row)
        layout.addLayout(grid)

        box.setLayout(layout)
        return box

    # ------------------------------------------------
    # FAKE DATA
    # ------------------------------------------------
    def update_fake_data(self):
        data = q.get()

        self.alt_label.setText(f"Altitude: {data['alt']} m")
        self.vel_label.setText(f"Velocity: {data['vel']} m/s")
        self.acc_label.setText(f"Accel: {data['ax']}, {data['ay']}, {data['az']} g")

        set_led(self.pyro_led, random.choice([True, False]))
        set_led(self.fc_led, True)

    # ------------------------------------------------
    # COMMAND HANDLING
    # ------------------------------------------------
    def send_button(self, cmd):
        self.cmd_input.setText(cmd)
        self.send_command()

    def send_command(self):
        cmd = self.cmd_input.text().strip()
        if not cmd:
            return

        timestamp = datetime.now().strftime("%H:%M:%S")
        self.cmd_history.append(f"[{timestamp}] SEND → {cmd}")

        # later:
        # serial.write(cmd.encode())

        self.cmd_input.clear()


# -----------------------------
# Run
# -----------------------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Dashboard()
    window.show()
    sys.exit(app.exec())
