import os
import numpy as np
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QMessageBox
)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt


class SignalAnalysisWindow(QMainWindow):
    def __init__(self, df_fft, signal=None, parent=None):
        """
        df_fft: DataFrame (frecuencias x canales) - tal como lo genera model_core.process_signal
        signal: señal original (opcional) - para cálculos de std/hist (si aplica)
        """
        super().__init__(parent)
        self.setWindowTitle("Análisis de señal - FFT")

        self.df = df_fft
        self.signal = signal

        central = QWidget()
        self.setCentralWidget(central)

        v = QVBoxLayout()
        central.setLayout(v)

        # Controls: label + combo + botones
        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel("Canal:"))
        self.combo = QComboBox()
        # columnas vienen como strings
        self.combo.addItems([str(c) for c in self.df.columns.tolist()])
        ctrl.addWidget(self.combo)

        self.btn_plot = QPushButton("Mostrar espectro (FFT)")
        self.btn_plot.clicked.connect(self.plot_fft)
        ctrl.addWidget(self.btn_plot)

        self.btn_std = QPushButton("Calcular STD y mostrar histograma")
        self.btn_std.clicked.connect(self.plot_std_hist)
        ctrl.addWidget(self.btn_std)

        v.addLayout(ctrl)

        # Matplotlib canvas
        self.fig, self.ax = plt.subplots(figsize=(6, 4))
        self.canvas = FigureCanvas(self.fig)
        v.addWidget(self.canvas)

        # initial plot
        if len(self.df.columns) > 0:
            self.plot_fft()

    def plot_fft(self):
        col = self.combo.currentText()
        try:
            y = np.array(self.df[col], dtype=float).ravel()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo extraer canal {col}: {e}")
            return

        # X axis = bin index (si tuvieras sample_rate, convertir a Hz)
        x = np.arange(len(y))

        self.ax.clear()
        self.ax.plot(x, y)
        self.ax.set_title(f"Espectro (canal {col})")
        self.ax.set_xlabel("Frecuencia (bin)")
        self.ax.set_ylabel("Magnitud")
        self.fig.tight_layout()
        self.canvas.draw()

    def plot_std_hist(self):
        # intenta tomar la señal original si existe
        if self.signal is None:
            # Si no hay señal original, calcular std sobre la columna FFT seleccionada
            col = self.combo.currentText()
            try:
                vals = np.array(self.df[col], dtype=float).ravel()
                std_val = np.std(vals)
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo calcular STD: {e}")
                return
        else:
            # señal original puede ser 1D/2D/3D -> elegir eje 0 o combinar
            # si es 1D
            try:
                arr = np.array(self.signal)
                if arr.ndim == 1:
                    std_val = float(np.std(arr))
                else:
                    # si hay canales, preguntar por combo e intentar extraer canal
                    col = int(self.combo.currentText())
                    # Si signal tiene shape (samples, channels) o (channels, samples) intentamos detectar:
                    if arr.shape[0] == len(self.df):
                        std_val = float(np.std(arr[:, col]))
                    elif arr.shape[-1] == len(self.df):
                        std_val = float(np.std(arr[:, col]))
                    else:
                        # fallback: std de toda la señal
                        std_val = float(np.std(arr))
            except Exception:
                std_val = float(np.std(arr))

        # Mostrar histograma del vector usado para std
        # Usaremos la columna FFT como histograma si no hay señal original
        col = self.combo.currentText()
        data = np.array(self.df[col], dtype=float).ravel()

        self.ax.clear()
        self.ax.hist(data, bins=30)
        self.ax.set_title(f"Histograma (canal {col}) — STD = {std_val:.4f}")
        self.ax.set_xlabel("Magnitud")
        self.ax.set_ylabel("Frecuencia")
        self.fig.tight_layout()
        self.canvas.draw()

        QMessageBox.information(self, "STD calculada", f"Desviación estándar: {std_val:.6f}")
