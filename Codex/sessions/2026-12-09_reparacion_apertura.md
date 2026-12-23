# Reparación de apertura, 2026-12-09

Solicitud: el usuario no puede abrir el programa.

Causa confirmada: el ejecutable del venv informó «No Python at» para el runtime
v26-1205, ausente. Se localizó v26-1208 con Python 3.12.16 y se sustituyeron las
referencias de pyvenv.cfg, conservando copia previa en config/.

Validación: importaciones de torch, PySide6 y GUI correctas; MainWindow creada,
mostrada y cerrada fuera de pantalla. Verificador de memoria correcto, 78 enlaces,
hash del modelo intacto y 352 imágenes presentes. Se inició pythonw/interfaz.py.
No se ejecutaron simulaciones ni entrenamiento ni se reinstalaron dependencias.

Decisión: reparación mínima del enlace al intérprete, manteniendo el venv existente.
Limitación: depende todavía del runtime de Codex; una actualización puede moverlo.
Continuar: usar Algoritmo/abrir_interfaz.cmd; comprobar ruta del intérprete si reaparece.
