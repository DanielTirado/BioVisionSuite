from PyQt5.QtWidgets import QMessageBox
from PyQt5.QtCore import QTimer

from src.view.login_view import LoginView
from src.view.main_view import MainView
from src.view.procesar_imagenes_view import ProcesarImagenesView
from src.model.model_core import ModelCore
from src.utils.db import MongoManager

# nueva ventana
from src.view.signal_analysis_view import SignalAnalysisWindow


class MainController:

    def __init__(self):
        self.model = ModelCore()
        self.db = MongoManager()

        # Vistas
        self.login_view = LoginView()
        self.main_view = None
        self.procesar_view = None
        self.signal_window = None

        self.logged_user = None

        # Botón login
        self.login_view.login_button.clicked.connect(self.validate_login)

    def show_login(self):
        self.login_view.show()

    def validate_login(self):
        username = self.login_view.user_input.text().strip()
        password = self.login_view.pass_input.text().strip()

        if self.model.validate_user(username, password):
            self.logged_user = username
            self.open_main_window(username)
        else:
            QMessageBox.warning(None, "Error", "Usuario o contraseña incorrectos")

    def open_main_window(self, username):
        self.main_view = MainView()
        self.main_view.label_user.setText(f"Usuario: {username}")

        # Eventos botones
        self.main_view.btn_load_dicom.clicked.connect(self.load_dicom)
        self.main_view.btn_load_nifti.clicked.connect(self.load_nifti)
        self.main_view.btn_load_png.clicked.connect(self.load_png)
        self.main_view.btn_load_signal.clicked.connect(self.load_signal)
        self.main_view.btn_load_csv.clicked.connect(self.load_csv)
        self.main_view.btn_capture.clicked.connect(self.capture_webcam)

        # intentar conectar logout si existe en UI
        if hasattr(self.main_view, "btn_logout"):
            self.main_view.btn_logout.clicked.connect(self.logout)

        # Eventos sliders
        self.main_view.slider_axial.valueChanged.connect(self.main_view.update_axial)
        self.main_view.slider_coronal.valueChanged.connect(self.main_view.update_coronal)
        self.main_view.slider_sagital.valueChanged.connect(self.main_view.update_sagital)

        self.login_view.close()
        self.main_view.show()

        # Captura automática al iniciar sesión
        QTimer.singleShot(800, self.take_login_capture)

    def logout(self):
        # cerrar sesión: limpiar y volver a login
        self.logged_user = None
        if self.main_view:
            self.main_view.close()
            self.main_view = None
        self.show_login()

    # Capturas
    def take_login_capture(self):
        username = self.logged_user or "alumno"
        img_path = self.model.capture_login_image(username)
        if img_path:
            QMessageBox.information(None, "Captura", f"Imagen guardada en:\n{img_path}")
            self.db.log_event(username, "login_capture", img_path)

    def capture_webcam(self):
        username = self.logged_user or "alumno"
        img_path = self.model.capture_login_image(f"{username}_manual")
        if img_path:
            QMessageBox.information(None, "Captura", f"Imagen guardada en:\n{img_path}")
            self.db.log_event(username, "captura_manual", img_path)

    def open_procesar_imagenes(self, img):
        # Procesamiento de imagenes se encarga de mostrar la imagen en el constructor
        self.procesar_view = ProcesarImagenesView(img)
        self.procesar_view.show()

    # CARGA DICOM
    def load_dicom(self):
        path = self.main_view.open_file_dialog("DICOM (*.dcm)")
        if not path:
            return
        vol, axial, coronal, sagittal = self.model.process_dicom(path)
        self.main_view.set_volume(vol)
        self.db.log_event(self.logged_user, "cargar_dicom", path)

    # CARGA NIFTI
    def load_nifti(self):
        path = self.main_view.open_file_dialog("NIFTI (*.nii *.nii.gz)")
        if not path:
            return
        vol, axial, coronal, sagittal = self.model.process_nifti(path)
        self.main_view.set_volume(vol)
        self.db.log_event(self.logged_user, "cargar_nifti", path)

    # CARGA PNG/JPG
    def load_png(self):
        path = self.main_view.open_file_dialog("Imagen (*.png *.jpg *.jpeg)")
        if not path:
            return
        img = self.model.process_png(path)
        self.db.log_event(self.logged_user, "cargar_png_jpg", path)
        self.open_procesar_imagenes(img)

    # CARGA SEÑAL MAT
    def load_signal(self):
        path = self.main_view.open_file_dialog("Archivo MAT (*.mat)")
        if not path:
            return

        try:
            signal, df_fft = self.model.process_signal(path)
        except Exception as e:
            QMessageBox.critical(None, "Error", f"Error procesando MAT: {e}")
            return

        # Asegurar nombres de columnas strings (por si acaso)
        df_fft.columns = df_fft.columns.astype(str)

        # Mostrar en tabla principal
        self.main_view.show_table(df_fft)

        # Guardar evento en BD/local
        self.db.log_event(self.logged_user, "cargar_mat", path)

        # Abrir ventana de análisis (permite seleccionar canal y ver FFT/STD)
        self.signal_window = SignalAnalysisWindow(df_fft, signal=signal, parent=self.main_view)
        self.signal_window.show()

    # CARGA CSV
    def load_csv(self):
        path = self.main_view.open_file_dialog("CSV (*.csv)")
        if not path:
            return
        df = self.model.load_csv(path)
        self.main_view.show_table(df)
        self.db.log_event(self.logged_user, "cargar_csv", path)
