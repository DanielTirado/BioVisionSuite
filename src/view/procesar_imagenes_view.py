import os
import cv2
import numpy as np
from datetime import datetime
from PyQt5 import uic
from PyQt5.QtWidgets import QMainWindow, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QFileDialog, QMessageBox
from PyQt5.QtGui import QPixmap, QImage


class ProcesarImagenesView(QMainWindow):

    def __init__(self, img_bgr):
        super().__init__()

        base = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        ui_path = os.path.join(base, "ui", "procesar_imagenes_view.ui")
        uic.loadUi(ui_path, self)

        self.label_preview = self.findChild(QLabel, "label_preview")
        self.tableWidget_proc = self.findChild(QTableWidget, "tableWidget_proc")

        self.btn_blur = self.findChild(QPushButton, "btn_blur")
        self.btn_gray = self.findChild(QPushButton, "btn_gray")
        self.btn_binary = self.findChild(QPushButton, "btn_binary")
        self.btn_edges = self.findChild(QPushButton, "btn_edges")
        self.btn_erode = self.findChild(QPushButton, "btn_erode")
        self.btn_dilate = self.findChild(QPushButton, "btn_dilate")
        self.btn_restore = self.findChild(QPushButton, "btn_restore")
        self.btn_guardar = self.findChild(QPushButton, "btn_guardar")
        self.btn_volver = self.findChild(QPushButton, "btn_volver")

        if img_bgr is None:
            path, _ = QFileDialog.getOpenFileName(self, "Abrir imagen", "", "Imagen (*.png *.jpg *.jpeg)")
            if not path:
                QMessageBox.warning(self, "Error", "No se recibió imagen.")
                self.close()
                return
            img_bgr = cv2.imread(path)

        self.original = img_bgr.copy()
        self.current = img_bgr.copy()

        # Conexiones
        self.btn_blur.clicked.connect(self.apply_blur)
        self.btn_gray.clicked.connect(self.apply_gray)
        self.btn_binary.clicked.connect(self.apply_binary)
        self.btn_edges.clicked.connect(self.apply_edges)
        self.btn_erode.clicked.connect(self.apply_erode)
        self.btn_dilate.clicked.connect(self.apply_dilate)
        self.btn_restore.clicked.connect(self.restore_original)
        self.btn_guardar.clicked.connect(self.save_result)
        self.btn_volver.clicked.connect(self.close)

        self.update_preview_and_table()

    def apply_blur(self):
        self.current = cv2.GaussianBlur(self.current, (7, 7), 0)
        self.update_preview_and_table()

    def apply_gray(self):
        gray = cv2.cvtColor(self.current, cv2.COLOR_BGR2GRAY)
        gray = cv2.normalize(gray, None, 50, 220, cv2.NORM_MINMAX)
        self.current = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        self.update_preview_and_table()

    def apply_binary(self):
        gray = cv2.cvtColor(self.current, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        self.current = cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)
        self.update_preview_and_table()

    def apply_edges(self):
        gray = cv2.cvtColor(self.current, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 80, 150)
        self.current = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        self.update_preview_and_table()

    def apply_erode(self):
        k = np.ones((3, 3), np.uint8)
        self.current = cv2.erode(self.current, k, 1)
        self.update_preview_and_table()

    def apply_dilate(self):
        k = np.ones((3, 3), np.uint8)
        self.current = cv2.dilate(self.current, k, 1)
        self.update_preview_and_table()

    def restore_original(self):
        self.current = self.original.copy()
        self.update_preview_and_table()

    # --- Helpers ---
    def update_preview_and_table(self):
        self.show_image(self.current)
        self.show_stats(self.current)

    def show_image(self, bgr):
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        h, w = rgb.shape[:2]
        qimg = QImage(rgb.data, w, h, 3 * w, QImage.Format_RGB888)
        self.label_preview.setPixmap(QPixmap.fromImage(qimg))
        self.label_preview.setScaledContents(True)

    def show_stats(self, bgr):
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape

        stats = [
            ("Width", w),
            ("Height", h),
            ("Min", int(gray.min())),
            ("Max", int(gray.max())),
            ("Mean", float(gray.mean())),
            ("Std", float(gray.std()))
        ]

        self.tableWidget_proc.setRowCount(len(stats))
        self.tableWidget_proc.setColumnCount(2)
        self.tableWidget_proc.setHorizontalHeaderLabels(["Propiedad", "Valor"])

        for i, (k, v) in enumerate(stats):
            self.tableWidget_proc.setItem(i, 0, QTableWidgetItem(str(k)))
            self.tableWidget_proc.setItem(i, 1, QTableWidgetItem(str(v)))

        self.tableWidget_proc.resizeColumnsToContents()

    def save_result(self):
        os.makedirs("results/procesados", exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = f"results/procesados/img_proc_{ts}.png"
        cv2.imwrite(path, self.current)
        QMessageBox.information(self, "Guardado", f"Imagen guardada en:\n{path}")
        return path
