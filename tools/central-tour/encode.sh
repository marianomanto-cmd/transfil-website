#!/usr/bin/env bash
# Une los tramos de seg/ y deja en public/ los tres MP4 y sus pósters.
# Los cuadros clave van solo al empezar cada etapa y durante los vuelos: con
# la cámara quieta, un cuadro clave cada dos segundos se ve como un parpadeo.
set -euo pipefail
cd "$(dirname "$0")"
for L in es en pt; do
  ls seg/${L}_*.mkv | sort | sed "s/.*/file '&'/" > "lista-$L.txt"
  ffmpeg -y -loglevel error -f concat -safe 0 -i "lista-$L.txt" \
    -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
    -c:v libx264 -preset slow -crf 26 -maxrate 3500k -bufsize 7000k -profile:v high \
    -g 9999 -sc_threshold 0 -force_key_frames 0,8,9.2,24,25.2,41,42.2,55,56.2,63.4,71,72.2 \
    -movflags +faststart \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
    -an "../../public/video/recorrido-central-$L.mp4"
  # Póster: la central completa, con su título (t = 5 s).
  python3 compose.py still 5 "$L"
  ffmpeg -y -loglevel error -i "out/s_${L}_5.png" -c:v libwebp -quality 84 "../../public/img/recorrido-central-$L.webp"
  rm "lista-$L.txt"
done
ls -la ../../public/video/recorrido-central-*.mp4 ../../public/img/recorrido-central-*.webp
