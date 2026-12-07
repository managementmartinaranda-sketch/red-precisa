# Red Precisa — prototipo

App web estática (un solo `index.html`). No necesita instalar nada ni compilar.

## Subir a Vercel (sin programar)
1. Entra a vercel.com e inicia sesión.
2. Opción rápida: instala la CLI (`npm i -g vercel`), abre una terminal en esta carpeta y escribe `vercel --prod`.
3. Opción con GitHub: sube esta carpeta a un repositorio y en Vercel elige **Add New → Project → Import**. En "Framework Preset" deja **Other** y no cambies nada más.

## Cuenta de demostración
- camila@demo.cl / demo1234 (horario fijo: lunes 7:37, para la demo guiada).
- Cualquier persona puede crear su propia cuenta; se guarda solo en su teléfono.

## Archivos
- `index.html`: la app.
- `rp-data.json`: paraderos, recorridos y frecuencias reales (GTFS oficial DTPM V166, julio 2026).
- `leaflet.js` y `leaflet.css`: librería del mapa (OpenStreetMap + CARTO).
- `manifest.webmanifest` e `icon-*`: para instalarla en el celular.

## Qué es real y qué es simulado
- Real: mapa, ubicación del teléfono, paraderos, recorridos, tiempos entre paradas y frecuencias (GTFS DTPM). La ruta y la hora de salida se calculan con esos datos y la hora del teléfono. Búsqueda de direcciones con OpenStreetMap (Nominatim).
- Simulado: posición en vivo de los buses (se estima con la frecuencia programada), patentes y saldos. En la versión final vendrían de Red Movilidad por la alianza.
