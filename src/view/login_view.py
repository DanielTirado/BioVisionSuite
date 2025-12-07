import os
from PyQt5 import uic
from PyQt5.QtWidgets import QWidget, QLineEdit, QPushButton, QLabel


class LoginView(QWidget):

    def __init__(self):
        super().__init__()

        base = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        ui_path = os.path.join(base, "ui", "login.ui")
        uic.loadUi(ui_path, self)

        self.user_input = self.findChild(QLineEdit, "user_input")
        self.pass_input = self.findChild(QLineEdit, "pass_input")
        self.login_button = self.findChild(QPushButton, "login_button")
