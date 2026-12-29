# Diagrama de máquinas (/conformado)

Modelo de la planta y render de las capas que usa `src/components/PlantDiagram.astro`.

- `lib.py`: piezas (caños, bridas, motores, válvulas).
- `central.py`: la central de filtración. Es el mismo modelo del recorrido 3D, con las cañerías cortadas en la boca.
- `planta.py`: línea de conformado, back, aplicador, torres, circuitos, luces y los dos encuadres.
- `post.py`: pasa los renders a webp y escribe `src/lib/plant-diagram.json`.

Conexiones y nombres: pág. 4 del catálogo de filtración publicado. Las medidas son estimadas; el dibujo es esquemático.

```sh
pip install bpy pillow
export PLANTA_OUT=/tmp/planta && mkdir -p $PLANTA_OUT
python3 planta.py ancho base,c0,c1,c2,c3 2400 40   # unos 8 min con 4 núcleos
python3 planta.py alto  base,c0,c1,c2,c3 1440 40
python3 post.py $PLANTA_OUT ../..
```
