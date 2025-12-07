"""
====================================================================
                MANUAL DE USUARIO – SISTEMA PMDA
     Plataforma de Manejo y Procesamiento de Datos Biomédicos
====================================================================

1. INTRODUCCIÓN
---------------
El sistema PMDA es una aplicación desarrollada en Python usando PyQt5
que permite visualizar, procesar y analizar distintos tipos de datos
biomédicos: imágenes médicas (DICOM, NIfTI, PNG/JPG), señales
biomédicas (.mat), y datos tabulares (CSV).

Está organizado bajo el patrón MVC (Modelo–Vista–Controlador)
para una estructura clara y modular.

Este manual guía paso a paso el uso del sistema.

--------------------------------------------------------------------

2. REQUISITOS DEL SISTEMA
-------------------------
- Python 3.10 o superior
- Librerías instaladas:
    PyQt5
    numpy
    pandas
    matplotlib
    scipy
    opencv-python
    pydicom
    nibabel
- Conexión a internet (solo para MongoDB si se usa logging)

--------------------------------------------------------------------

3. INICIO DE LA APLICACIÓN
--------------------------
Para ejecutar el sistema:

    python main.py

Se abrirá la ventana de *Inicio de Sesión*.

--------------------------------------------------------------------

4. INICIO DE SESIÓN
-------------------
En la ventana de login debe ingresar:

- Usuario
- Contraseña
- Hacer clic en “Iniciar sesión”

El sistema valida las credenciales registradas en users.xml.

Credenciales por defecto:
    Usuario: alumno
    Contraseña: alumno123

Si las credenciales son correctas, se realiza:
    ✓ Captura desde webcam
    ✓ Registro del evento en MongoDB
    ✓ Apertura de la ventana principal

--------------------------------------------------------------------

5. VENTANA PRINCIPAL (MainView)
-------------------------------
La ventana principal contiene los módulos:

Botones disponibles:
    - Cargar DICOM
    - Cargar NIfTI
    - Cargar PNG/JPG
    - Cargar Señal (.mat)
    - Cargar CSV
    - Procesar imágenes (vista secundaria)
    - Análisis de señales (FFT)

Elementos visuales:
    - Vista axial
    - Vista coronal
    - Vista sagital
    - Sliders para desplazar cortes
    - Tabla para datos
    - Indicador con el nombre del usuario

--------------------------------------------------------------------

6. VISUALIZACIÓN DE IMÁGENES MÉDICAS
------------------------------------
Al cargar un archivo DICOM o NIfTI:

1) Haga clic en "Cargar DICOM" o "Cargar NIfTI".
2) Seleccione el archivo.
3) La aplicación muestra:
        - corte axial
        - corte coronal
        - corte sagital
4) Mueva los sliders para recorrer el volumen.

Si la imagen es 2D, solo se muestra un plano disponible.

--------------------------------------------------------------------

7. PROCESAMIENTO DE IMÁGENES (PNG/JPG)
--------------------------------------
Al cargar una imagen general, se abre la ventana
ProcesarImagenesView.

Opciones de procesamiento disponibles:
    - Blur (desenfoque)
    - Escala de grises
    - Binarización (Otsu)
    - Detección de bordes (Canny)
    - Erosión
    - Dilatación
    - Restaurar imagen original
    - Guardar imagen procesada

La ventana también incluye una tabla con valores de:
    Width, Height, Min, Max, Mean, Std

--------------------------------------------------------------------

8. ANÁLISIS DE SEÑALES (FFT)
----------------------------
Al cargar un archivo MAT, se abre SignalAnalysisWindow.

Funciones disponibles:
    ✓ Seleccionar canal
    ✓ Mostrar FFT (espectro de frecuencia)
    ✓ Calcular desviación estándar
    ✓ Ver histograma del canal seleccionado

Cada canal aparece automáticamente en un ComboBox.

--------------------------------------------------------------------

9. DATOS TABULARES (CSV)
------------------------
Este módulo permite visualizar y graficar columnas de un CSV.

Pasos:
    1. Presione “Cargar CSV”.
    2. Seleccione el archivo.
    3. Los datos aparecen en una QTableWidget.
    4. En la lista lateral, seleccione al menos 4 columnas.
    5. Presione “Graficar columnas seleccionadas”.

Características:
    - Muestra tabla completa (QTableWidget)
    - Lista de columnas seleccionables (MultiSelection)
    - Debe elegir mínimo 4 columnas
    - Se genera 1 gráfico por cada columna seleccionada

--------------------------------------------------------------------

10. SISTEMA DE REGISTRO Y LOGS
------------------------------
Cada inicio de sesión registra:
    - Fecha y hora
    - Usuario
    - Resultado de autenticación
    - Captura de la webcam

Los logs se guardan en MongoDB (si está habilitado).

Las capturas se almacenan en:
    /captures/

--------------------------------------------------------------------

11. CIERRE DE SESIÓN
---------------------
Según la configuración de la interfaz, el usuario puede:
    - Cerrar la ventana principal
    - Volver automáticamente al login
    - Limpiar información temporal del usuario

--------------------------------------------------------------------

12. ESTRUCTURA DEL PROYECTO
----------------------------
El proyecto sigue la estructura:

    main.py
    config/
        app_config.json
        users.xml
    src/
        model/
        view/
        controller/
    ui/
    captures/
    results/

--------------------------------------------------------------------

13. ERRORES COMUNES Y SOLUCIONES
--------------------------------
1) Error: “No se puede cargar el archivo”.
   Causa: formato no compatible.
   Solución: revise la extensión.

2) Error: “Debe seleccionar mínimo 4 columnas”.
   Solución: seleccione más columnas en la lista.

3) FFT no muestra nada.
   Solución: seleccione otro canal válido.

4) Las vistas 3D no aparecen.
   Causa: imagen 2D.
   Solución: use un archivo volumétrico.

--------------------------------------------------------------------

14. CONTACTO Y SOPORTE
----------------------
Para asistencia técnica, revisar el repositorio del proyecto
o contactar al responsable del desarrollo.

====================================================================
FIN DEL MANUAL DE USUARIO
====================================================================
"""