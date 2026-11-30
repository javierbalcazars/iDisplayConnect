# Pruebas

## Entorno utilizado

CachyOS x86_64, KDE Plasma 6.8.3 con Wayland, Python 3.14.10, GStreamer 1.28.9, PipeWire 1.6.12 y usbmuxd 1.1.1; iPad `iPad2,5` con iOS 9.3.5 y Splashtop Wired XDisplay por USB. Los resultados describen únicamente este equipo y no garantizan el comportamiento en otros sistemas.

## Comprobaciones

- Detección del iPad por usbmuxd e intercambio con XDisplay.
- Imagen en el iPad, pantalla extendida y duplicada; cambios de modo comprobados de forma interactiva.
- La interfaz abre y puede ocultarse y recuperarse desde la bandeja. El menú incluye la opción de salir y desconectar.
- HASHI: `../../.venv/bin/python -m unittest discover -s tests -t .` desde `hashi/python`: 289 pruebas aprobadas en la configuración local. En CI algunas pruebas de entorno opcionales pueden omitirse.
- iDisplayConnect: `.venv/bin/python -m unittest discover -s tests -v`: 20 pruebas cubren la botonera, configuración, diagnóstico, ritmo y traducción de toques a movimiento/clic, incluidos fallos del auxiliar KWin.
- Auxiliar KWin: `make -C kwin-helper EXTRA_CFLAGS=-Werror`; compilación limpia sin avisos.
- CI: las pruebas de iDisplayConnect y HASHI, la validación de metadata, la sintaxis de Python y shell, y la compilación del helper pasan en GitHub Actions.
- Se ha construido un AppImage y comprobado su arranque, conexión USB e imagen en el equipo indicado. El AppImage conserva dependencias del sistema, por lo que no se ha validado como paquete universal.
- El AppImage 1.0.0 se construyó desde `main` con appimagetool 1.9.1; se verificaron metadata, licencias, contenido y arranque. En una prueba interactiva de esta versión, la persona usuaria confirmó conexión USB e imagen en el iPad, toque y arrastre en modo Pantalla, y cambios entre duplicar y extender sin interrumpir la conexión. Esto valida el flujo principal en el único equipo descrito; no equivale a una prueba prolongada de estabilidad ni a validación en otros sistemas.
- En el candidato posterior a 1.0.0, con runtime estático y Pillow del sistema, se confirmaron conexión, imagen, toque, arrastre y cambios entre duplicar y extender sin desconexión. Para esta prueba se añadió temporalmente el Pillow del entorno virtual al `PYTHONPATH`, porque `/usr/bin/python3` no tiene `python-pillow` instalado. La prueba no verifica el arranque normal hasta instalar ese paquete.

## Rendimiento

Durante una sesión conectada de la beta inicial se observó aproximadamente 41,2 % de un núcleo de CPU y 77,8 MiB de memoria residente para el proceso de transmisión en una muestra de 10 segundos. Es una medición puntual, no una prueba comparativa controlada; puede variar con el contenido, equipo y configuración. No se midieron latencia, consumo de GPU ni estabilidad prolongada. Se identificó un límite de frecuencia que no se aplicaba correctamente y se modificó el bucle para respetar 15 fotogramas por segundo como máximo. En una segunda muestra de 10 segundos con la versión corregida se observaron aproximadamente 21,3 % de un núcleo y 73,3 MiB; se confirmó visualmente la imagen en el iPad. Las muestras no se realizaron con una carga visual controlada, por lo que no permiten atribuir toda la diferencia exclusivamente al cambio.

En una prueba posterior con límite de 30 fps, la persona usuaria confirmó una mejora visual de la fluidez. En intervalos de cinco segundos se observaron capturas entre 16,7 y 24,1 fps y envíos entre 5,4 y 22,7 fps; las cifras variaron con la actividad y el envío evita repetir imágenes sin cambios, por lo que no representan una velocidad de pantalla constante. No se midió el consumo de CPU de esta configuración ni la latencia.

Con el límite configurado en 60 fps y movimiento de ventanas se observaron muestras de cinco segundos de hasta 58,4 fps de captura y 55,4 fps de envío; la persona usuaria confirmó mayor fluidez. Son mediciones puntuales de captura y envío, no una medición de fotogramas mostrados por el iPad ni garantía de 60 fps sostenidos. Se comprobó que la interfaz envía la opción de 60 fps al proceso, la bloquea durante la conexión y la libera al desconectar.

La resolución experimental 1024 × 768 mostró el escritorio correctamente en el iPad de prueba, según confirmación visual. Es una comprobación breve, insuficiente para comparar rendimiento o confirmar compatibilidad con otros iPad. Con la captura habitual de 1280 × 960, se comprobó la recuperación de la sesión al cambiar a duplicado y nuevamente a extendido con la consulta de KDE en segundo plano. La interfaz se verificó con 60 fps seleccionados al abrir y la alternativa de 30 fps disponible.

Se probó en el iPad la botonera táctil: se recibieron coordenadas por USB, se abrió KCalc al tocar su botón. Se probó agregar y quitar accesos desde el administrador de la ventana usando una configuración temporal; la edición desde el iPad fue retirada. Las pruebas automatizadas cubren persistencia, límites de botones, edición y prevención de lanzamientos accidentales. En la versión 1.0.0, la persona usuaria confirmó que el toque sobre controles del escritorio y el arrastre de ventanas funcionan en modo Pantalla. Esta prueba interactiva se realizó en el equipo descrito y no comprueba multitáctil ni otros sistemas.
