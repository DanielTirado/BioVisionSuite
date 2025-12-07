import os
import cv2
import numpy as np
import pandas as pd
import scipy.io as sio
import pydicom
import nibabel as nib
import xml.etree.ElementTree as ET
from datetime import datetime
import time


class ModelCore:

    def __init__(self):
        self.users_xml = "config/users.xml"

        # Rutas
        self.temp_dir = "temp"
        self.results_root = "results"
        self.login_caps_dir = "results/capturas_login"
        self.dicom_info_dir = "results/dicom_info"
        self.fft_dir = "results/signals_fft"
        self.hist_dir = "results/signals_hist"
        self.csv_plots_dir = "results/csv_plots"

        for d in [
            self.temp_dir, self.results_root, self.login_caps_dir,
            self.dicom_info_dir, self.fft_dir, self.hist_dir, self.csv_plots_dir
        ]:
            os.makedirs(d, exist_ok=True)

    # ------------- Validación usuario ----------
    def validate_user(self, u, p):
        try:
            tree = ET.parse(self.users_xml)
            root = tree.getroot()

            for user in root.findall("user"):
                usr = user.find("username").text
                pwd = user.find("password").text
                if usr == u and pwd == p:
                    return True
        except Exception as e:
            print("ERROR leyendo users.xml:", e)
            return False

        return False

    # ------------- Captura webcam ----------
    def capture_login_image(self, username="alumno"):
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

        if not cap.isOpened():
            print("[ERROR] Cámara no disponible")
            return None

        time.sleep(1)
        ret, frame = cap.read()
        cap.release()

        if not ret:
            return None

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX).astype("uint8")

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(self.login_caps_dir, f"{username}_{ts}.png")
        cv2.imwrite(path, gray)
        return path

    # ------------- DICOM ----------
    def process_dicom(self, path):
        dcm = pydicom.dcmread(path)
        img = dcm.pixel_array.astype(np.int16)

        slope = float(getattr(dcm, "RescaleSlope", 1))
        intercept = float(getattr(dcm, "RescaleIntercept", 0))
        hu = img * slope + intercept

        # Metadata
        metadata = {
            "PatientName": str(getattr(dcm, "PatientName", "")),
            "PatientID": str(getattr(dcm, "PatientID", "")),
            "StudyDate": str(getattr(dcm, "StudyDate", "")),
            "Modality": str(getattr(dcm, "Modality", "")),
            "Manufacturer": str(getattr(dcm, "Manufacturer", "")),
        }
        df = pd.DataFrame([metadata])
        name = os.path.basename(path).replace(".dcm", "")
        df.to_csv(os.path.join(self.dicom_info_dir, f"{name}_metadata.csv"), index=False)

        if hu.ndim == 3:
            axial = hu[hu.shape[0] // 2]
            coronal = hu[:, hu.shape[1] // 2, :]
            sagittal = hu[:, :, hu.shape[2] // 2]
        else:
            axial = coronal = sagittal = hu

        return hu, axial, coronal, sagittal

    # ------------- NIFTI ----------
    def process_nifti(self, path):
        nii = nib.load(path)
        img = nii.get_fdata()

        axial = img[img.shape[0] // 2]
        coronal = img[:, img.shape[1] // 2, :]
        sagittal = img[:, :, img.shape[2] // 2]

        return img, axial, coronal, sagittal

    # ------------- PNG/JPG ----------
    def process_png(self, path):
        return cv2.imread(path)

    # ------------- Señal MAT ----------
    def process_signal(self, path, sample_rate=None):
        """
        Carga un .mat y retorna (signal, df_fft)
        - Acomoda FFT a 2D para pandas (manipula 1D, 2D, 3D+)
        - Guarda CSV automático en results/signals_fft/
        - sample_rate opcional (no usado para cálculo de FFT aquí, solo para anotaciones)
        """
        mat = sio.loadmat(path)

        # intentar detectar la variable útil
        keys = [k for k in mat.keys() if not k.startswith("__")]
        if len(keys) == 0:
            raise ValueError("No se encontraron variables válidas en el MAT")

        key = keys[0]
        signal = np.array(mat[key])

        # FFT a lo largo del eje 0 (tiempo -> frecuencia)
        try:
            fft_vals = np.abs(np.fft.rfft(signal, axis=0))
        except Exception as e:
            # si algo raro con ejes, intentar rfft de la señal plana
            print("Aviso: FFT directa falló, intentando rfft de la señal plana:", e)
            fft_vals = np.abs(np.fft.rfft(signal.ravel()))

        # Normalizar a 2D para pandas:
        if fft_vals.ndim == 1:
            fft_vals = np.expand_dims(fft_vals, axis=1)  # (Nfreq, 1)
        elif fft_vals.ndim > 2:
            # Promediar el último eje (por ejemplo canales extra) -> queda 2D
            fft_vals = fft_vals.mean(axis=fft_vals.ndim - 1)

        # Crear DataFrame (filas = frecuencias, columnas = canales/series)
        df_fft = pd.DataFrame(fft_vals)

        # Asegurar columnas como strings (para Qt)
        df_fft.columns = df_fft.columns.astype(str)

        # Guardar CSV automático
        name = os.path.basename(path).replace(".mat", "")
        csv_path = os.path.join(self.fft_dir, f"{name}_fft.csv")
        try:
            df_fft.to_csv(csv_path, index=False)
        except Exception as e:
            print("No se pudo guardar CSV FFT:", e)

        return signal, df_fft

    # ------------- CSV ----------
    def load_csv(self, path):
        return pd.read_csv(path)
