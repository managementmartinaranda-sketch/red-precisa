# Red Precisa

Prototipo de **Red Precisa**: te dice a qué hora salir para llegar a tiempo a clases. Plataforma aliada de Red Movilidad (proyecto académico).

- App: carpeta `app/` (estática, se publica en Vercel con Root Directory = `app`).
- Datos reales: `data/gtfs/build.py` genera `app/rp-data.json` desde el GTFS oficial de la DTPM.
- Contexto completo para Claude Code: `CLAUDE.md`.

## Probar en tu computador
```bash
cd app
python3 -m http.server 8766
# abre http://localhost:8766
```

## Actualizar los datos de transporte
1. Descarga el GTFS vigente desde dtpm.cl y descomprímelo en `data/gtfs/raw/`.
2. `python3 data/gtfs/build.py data/gtfs/raw`
