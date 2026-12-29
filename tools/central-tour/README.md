# Recorrido de la central de filtración (video)

Fuente del video que abre la sección 02 de `/conformado`
(`src/components/CentralTour.astro`). Es una central completa modelada en
Blender a partir de las fotos de las centrales de Trans-Fil, con su proceso en
marcha: seis capítulos, cámara que vuela a cada etapa, carcasas que se vuelven
transparentes, rótulos con línea guía, estado del PLC y el fluido con el color
de su estado. Todo es modelo propio, no hay material de terceros.

Hay un MP4 por idioma, porque los textos están en la imagen. La imagen 3D no
lleva texto: se renderiza una sola vez y los rótulos se agregan después.

## Archivos

| Archivo | Qué tiene |
|---|---|
| `lib.py`, `central.py` | Materiales, piezas y la geometría de la central (metros, z hacia arriba). `chapa.png` y `hmi.png` son la placa y la pantalla del tablero. |
| `tour3d.py` | La central animada: cámara por capítulo (`P`, `SEG`), piezas y fluidos que se mueven (`DYN`) y los cortes (`f01` a `f04`). |
| `render.py`, `depth.py`, `exr2npy.py`, `warp.py`, `fix.py` | Vuelos de cámara: cuadros clave, su profundidad y los cuadros intermedios. |
| `cuts.py`, `strips.py`, `interp.py` | Los cortes con el proceso en marcha (F01, F02 y F03). Solo renderiza la zona que se mueve. |
| `texts.py`, `labels.py` | Todos los textos en es / en / pt, y dónde va cada rótulo. |
| `compose.py` | Une imagen, flujo en los caños, rótulos y paneles. |
| `encode.sh` | Arma `public/video/recorrido-central-<idioma>.mp4` (H.264) y los pósters `public/img/recorrido-central-<idioma>.webp`. |

## Volver a renderizar

```bash
npm install                                            # en la raíz
npm install --no-save @fontsource-variable/archivo @fontsource-variable/inter   # rótulos (Inter solo para la Δ)
cd tools/central-tour
pip install bpy numpy opencv-python-headless pillow    # Blender sin interfaz, por CPU
python3 render.py solid f04 && python3 depth.py solid f04 && python3 exr2npy.py
python3 warp.py solid 0 1840 && python3 warp.py f04 0 9999
python3 fix.py                                         # zonas donde la reproyección deja restos
python3 cuts.py f01 f03 f02                            # lo más largo; retoma si se corta
python3 strips.py 2 && python3 interp.py 665 998         # F02: goteo y cuadros intermedios
python3 compose.py seg 0 2025                          # se puede partir en tramos y correr en paralelo
./encode.sh
```

Para mirar un instante con sus rótulos: `python3 compose.py still 12,30 es,en`
(segundos, idiomas); queda en `out/`.

Si cambia solo un texto, alcanza con `compose.py` y `encode.sh`: no hay que
renderizar de nuevo.

## Si cambian los tiempos

Los capítulos están en `CH` (`compose.py`) y en `SEG` (`tour3d.py`). Si se
mueven, hay que actualizar `centralTour.chapters[].t` en
`src/i18n/landings.ts` y la duración que figura en `centralTour.eyebrow`.
