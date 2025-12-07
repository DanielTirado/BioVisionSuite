import os
import numpy as np
import cv2
from PyQt5 import uic
from PyQt5.QtGui import QPixmap, QImage
from PyQt5.QtWidgets import QMainWindow, QFileDialog, QLabel, QTableWidget, QTableWidgetItem, QPushButton, QSlider


class MainView(QMainWindow):

    def __init__(self):
        super().__init__()

        base = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        ui_path = os.path.join(base, "ui", "main_window.ui")
        uic.loadUi(ui_path, self)

        # Botones
        self.btn_load_dicom = self.findChild(QPushButton, "btn_load_dicom")
        self.btn_load_nifti = self.findChild(QPushButton, "btn_load_nifti")
        self.btn_load_png = self.findChild(QPushButton, "btn_load_png")
        self.btn_load_signal = self.findChild(QPushButton, "btn_load_signal")
        self.btn_load_csv = self.findChild(QPushButton, "btn_load_csv")
        self.btn_capture = self.findChild(QPushButton, "btn_capture")

        # Labels imagen
        self.label_axial = self.findChild(QLabel, "label_axial")
        self.label_coronal = self.findChild(QLabel, "label_coronal")
        self.label_sagital = self.findChild(QLabel, "label_sagital")

        # Sliders
        self.slider_axial = self.findChild(QSlider, "slider_axial")
        self.slider_coronal = self.findChild(QSlider, "slider_coronal")
        self.slider_sagital = self.findChild(QSlider, "slider_sagital")

        for s in [self.slider_axial, self.slider_coronal, self.slider_sagital]:
            s.setEnabled(False)

        self.tableWidget = self.findChild(QTableWidget, "tableWidget")
        self.label_user = self.findChild(QLabel, "label_user")

        self.current_volume = None

    def open_file_dialog(self, filters):
        path, _ = QFileDialog.getOpenFileName(self, "Abrir archivo", "", filters)
        return path

    def show_slice(self, img2d, lw):
        if img2d is None:
            return

        img2d = cv2.normalize(img2d, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)

        qimg = QImage(img2d.data, img2d.shape[1], img2d.shape[0], img2d.shape[1], QImage.Format_Grayscale8)
        lw.setPixmap(QPixmap.fromImage(qimg))
        lw.setScaledContents(True)

    def set_volume(self, vol):
        self.current_volume = vol

        if vol.ndim == 2:
            self.show_slice(vol, self.label_axial)
            self.label_coronal.setText("No disponible")
            self.label_sagital.setText("No disponible")
            for s in [self.slider_coronal, self.slider_sagital]:
                s.setEnabled(False)
            return

        if vol.ndim == 3:
            z, y, x = vol.shape
            self.slider_axial.setEnabled(True)
            self.slider_coronal.setEnabled(True)
            self.slider_sagital.setEnabled(True)

            self.slider_axial.setMaximum(z - 1)
            self.slider_coronal.setMaximum(y - 1)
            self.slider_sagital.setMaximum(x - 1)

            self.show_slice(vol[z // 2], self.label_axial)
            self.show_slice(vol[:, y // 2, :], self.label_coronal)
            self.show_slice(vol[:, :, x // 2], self.label_sagital)

    def update_axial(self):
        if self.current_volume is not None:
            idx = self.slider_axial.value()
            self.show_slice(self.current_volume[idx], self.label_axial)

    def update_coronal(self):
        if self.current_volume is not None:
            idx = self.slider_coronal.value()
            self.show_slice(self.current_volume[:, idx, :], self.label_coronal)

    def update_sagital(self):
        if self.current_volume is not None:
            idx = self.slider_sagital.value()
            self.show_slice(self.current_volume[:, :, idx], self.label_sagital)

    def show_table(self, df):
        self.tableWidget.setRowCount(df.shape[0])
        self.tableWidget.setColumnCount(df.shape[1])
        self.tableWidget.setHorizontalHeaderLabels(df.columns)

        for i in range(df.shape[0]):
            for j in range(df.shape[1]):
                self.tableWidget.setItem(i, j, QTableWidgetItem(str(df.iloc[i, j])))
