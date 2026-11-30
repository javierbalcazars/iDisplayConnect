# Registro de cambios

## Sin publicar

- El AppImage usa Pillow del sistema y ya no exige Python 3.14 específicamente.
- El runtime estático oficial evita depender de `libfuse3.so.4` como biblioteca dinámica del sistema.
- Se retiró el script antiguo de duplicación basado en capturas de Spectacle.

## 1.0.0 — 2026-11-30

Primera versión estable de iDisplayConnect para el entorno de soporte descrito en el README.

- Conecta por USB un iPad que ejecuta Splashtop Wired XDisplay y crea una pantalla virtual de KDE.
- Permite duplicar o extender el escritorio desde las opciones de pantalla de KDE.
- En modo Pantalla, recibe toques de un dedo como movimiento, clic y arrastre del puntero.
- Incluye una botonera táctil para abrir hasta 12 aplicaciones, administradas desde el computador.
- Permite elegir un límite de 30 o 60 fps; 60 fps es el valor predeterminado.
- Incluye bandeja del sistema, comprobación de dependencias y documentación de instalación.

## Límites conocidos

- El soporte probado se limita a CachyOS x86_64, KDE Plasma 6 con Wayland y el iPad mini 1 (`iPad2,5`) con iOS 9.3.5 y Wired XDisplay. No se ha verificado compatibilidad con otras distribuciones, equipos o versiones de iOS.
- El AppImage necesita dependencias del sistema, incluido Python 3.14; no es autónomo.
- La entrada del escritorio es de un dedo y usa eventos de puntero; no ofrece multitáctil.
- La frecuencia efectiva depende del sistema, el contenido y el USB; 60 fps es un límite, no una garantía.
