# Clips de proceso (sección Aplicaciones del inicio)

Generan los siete videos cortos en bucle de `FlowDiagram.astro` (`flow-dirty`,
`flow-filter`, `flow-clean`) y `MachineDiagram.astro` (`app-a01` a `app-a04`),
con su imagen fija. Todo es modelo propio en Blender: no hay material de terceros.

```sh
pip install bpy numpy opencv-python-headless pillow   # Blender sin interfaz, por CPU
python3 scenes.py a02 0.7 960 16     # vista previa: escena, instante (0 a 1), ancho, muestras → out/
python3 final.py a02                 # los 72 cuadros → fr/a02/ (retoma si se corta)
python3 post.py ../../public a02     # compone, codifica y deja /img/*.webp y /video/*.mp4
```

Escenas: `modulo` (02 Filtración), `sucio`, `limpio`, `a01`, `a02`, `a03`, `a04`.

- `kit.py`: piezas comunes (cuba en corte, banda filtrante, tambor magnético, disco de aceite,
  carro, sprays, caño de retorno). Usa `lib.py` y los materiales de `../plant-diagram`.
- `t` va de 0 a 1 y todo es periódico: el cuadro 72 sería igual al 0. Si agrega un movimiento,
  tiene que dar una cantidad entera de vueltas o avanzar un paso exacto del patrón por ciclo.
- Código de color: marrón = fluido sucio y sólidos; azul = fluido limpio; ámbar = aceite.
- Lo que retiene en cada clip sale de la SOLUCIÓN de esa tarjeta en `content.ts`, y las tres
  etapas del 02 salen de `/conformado`. Si cambian esos textos, revisar los clips.
