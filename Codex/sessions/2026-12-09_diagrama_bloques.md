# Sesión: diagrama de bloques, 2026-12-09

Zona America/Guayaquil. Solicitud: añadir al informe un diagrama de bloques
sobre la estructura del sistema. Se consultaron el código actual y las
preferencias documentales; no se cambió código científico.

Se creó un PDF vectorial y su generador en `Figuras/Metodologia/`, con entrada,
parches, convoluciones del codificador, proyección latente, paquetes, PEC,
recepción por ID, máscara, convoluciones del decodificador y salida RGB. La
evaluación posterior figura discontinua y la referencia original no entra en
el receptor. La figura se incorporó a la subsección del sistema de transmisión
y reconstrucción, preservando el resto del informe.

Validación: inspección de capas en `model.py`, PDF renderizado e inspeccionado,
nueve figuras con rutas existentes, etiquetas únicas y referencias resueltas.
[Registro](../config/validacion_bloques_2026-12-09.json). No se compiló el informe
ni se ejecutó entrenamiento/inferencia; la recuperación ligera se registra en
[VALIDACION.md](../VALIDACION.md).

Continuar sustituyendo el `.tex` y subiendo el nuevo PDF en Overleaf dentro
de `Figuras/Metodologia/`. La revisión del PDF completo permanece pendiente
si el usuario solicita compilar. Preferencias vigentes en
[CONTEXTO.md](../CONTEXTO.md).
