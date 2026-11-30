# Componentes de terceros

Este proyecto es independiente; no está afiliado a Splashtop, Apple, HASHI ni Tandem. Los nombres de productos se usan para identificar interoperabilidad y pertenecen a sus respectivos titulares. No se incluye software ni recursos de Splashtop o Apple.

## HASHI

[HASHI](https://github.com/ASPRNG-PRGMR/hashi), de The HASHI contributors. Se incorpora sin modificaciones mediante el submódulo `hashi`, fijado a `a62f85563a6920f5e3b3aba78f19818f34f0472b`. El proyecto ofrece licencia MIT o Apache-2.0, a elección. Para esta distribución se elige MIT; el aviso de copyright y la licencia íntegra están en `hashi/LICENSE-MIT`. El texto Apache se conserva en `hashi/LICENSE-APACHE`. Consulte también los avisos del propio submódulo.

## Tandem y protocolos Wayland

`kwin-helper/tandem-kwin-helper.c` y `kwin-helper/Makefile` proceden de [Tandem](https://github.com/saharshbaiju/tandem), revisión `8bc21522e7d9d665fcfd57651283f25aa34da69e`, ruta `linux/kwin-helper/`. El auxiliar está modificado por iDisplayConnect: al cerrarse, también libera el botón izquierdo emulado para evitar dejar un clic pulsado si se interrumpe la sesión USB. Tandem se distribuye bajo GPL-3.0; se conservan los avisos y se incluye la licencia en `kwin-helper/LICENSE` y en `LICENSE`.

Los archivos de `kwin-helper/protocols/` proceden de Tandem, que los identifica como copias sin cambios de plasma-wayland-protocols 1.23.0 y wayland-protocols 1.50:

- `fake-input.xml`: Copyright 2015 Martin Gräßlin, LGPL-2.1-or-later.
- `zkde-screencast-unstable-v1.xml`: Copyright 2020–2021 Aleix Pol Gonzalez, LGPL-2.1-or-later.
- `xdg-output-unstable-v1.xml`: Copyright 2017 Red Hat Inc., licencia MIT incluida en el propio archivo.

Los avisos originales se conservan en los archivos XML y el texto de LGPL-2.1-or-later está en `licencias/LGPL-2.1-or-later.txt`.

## Dependencias instaladas por separado

Python, Pillow, PyGObject, GTK, Ayatana AppIndicator, GStreamer, PipeWire, Wayland, KDE Plasma y usbmuxd son proyectos independientes sujetos a sus respectivas licencias. Este repositorio de código fuente no los redistribuye. Las obligaciones y avisos de una distribución binaria deben evaluarse para todos los componentes incluidos en ella.

## AppImage distribuido

El procedimiento de `packaging/` crea un AppImage que incorpora Pillow 13.0.0 y las bibliotecas nativas de su wheel. El paquete conserva el archivo `pillow-13.0.0.dist-info/licenses/LICENSE` y sus inventarios SBOM. También incorpora una variante del runtime de [AppImage type2-runtime](https://github.com/AppImage/type2-runtime), revisión `fedfad51acc2860b2916a1eef32ba4a500ff31ef`, compilada con squashfuse 0.5.2 y enlazada dinámicamente con libfuse3 del sistema. La variante modifica las opciones de compilación respecto de upstream y no aplica su parche a libfuse; la receta está en `packaging/crear-runtime-dinamico.sh`. Los avisos del runtime y squashfuse se incluyen en el paquete. Las demás dependencias dinámicas se obtienen del sistema del usuario y conservan sus propias licencias. El archivo de fuentes de cada release contiene el código fuente y las recetas de construcción; consulta `packaging/README.md` para identificar sus insumos y límites.
