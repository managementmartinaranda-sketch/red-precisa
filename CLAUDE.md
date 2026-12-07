# Red Precisa — contexto para Claude Code

Proyecto universitario de innovación (UX/UI). Responde y escribe siempre en **español de Chile**, directo y sin relleno.

## Qué es
**Red Precisa** es una plataforma **aparte de Red Movilidad, con interfaz propia y en alianza con ella**. Le dice al estudiante de educación superior **a qué hora salir de su casa** para llegar a tiempo, en vez de solo cuánto falta para el bus.
- Concepto creativo de la campaña: **«Deja de adivinar»**. Beneficio: salir a la hora justa.
- Módulos: **Mi Rutina** (hora de salida personal, margen según el día, aviso solo si algo cambia) y **Red Campus** (puntos canjeables por viajes TNE, en alianza con instituciones de educación superior).
- IA invisible: **sin chatbot**. Trabaja por detrás.
- **Conversión = activar Mi Rutina** (guardar el horario y los avisos). Red Campus es el incentivo y la herramienta de **lealtad**; la TNE es la vía para detectar la rutina, no una conversión.

## Reglas que no se rompen
- **No mencionar la USACH** ni ninguna institución por nombre: decir «instituciones de educación superior» o «Universidad».
- Red Precisa **no es una sección dentro de la app Red**: es otra app, aliada.
- No prometer «tiempos exactos». Lo diferencial es la confiabilidad («llegas a tiempo 9 de cada 10 veces»), el aviso proactivo y que no hay que pedírselo cada día. Google Maps y Moovit ya permiten «llegar a las 8:30»: no decir que somos los únicos que calculan la hora de salida.
- Es un **lanzamiento de plataforma**, no un piloto (marzo a agosto de 2027).
- Ser honesto sobre lo real y lo simulado (ver abajo).

## Estructura
- `app/` — sitio estático que se publica en Vercel (Root Directory = `app`).
  - `index.html`: toda la app (HTML + CSS + JS vanilla en un IIFE). Estado `S`, `render()` reconstruye `#phone`, acciones con `data-act`, páginas apiladas en `PAGES`.
  - `rp-data.json`: paraderos, recorridos, tiempos entre paradas y frecuencias del **GTFS oficial DTPM** (generado por `data/gtfs/build.py`).
  - `leaflet.js` / `leaflet.css`: mapa (teselas CARTO + OpenStreetMap). Búsqueda de direcciones: Nominatim.
- `data/gtfs/build.py` — regenera `app/rp-data.json` desde un GTFS descomprimido: `python3 data/gtfs/build.py ruta/al/gtfs`.
- `assets/` — logo (SVG/PNG) y pantallas para la presentación.
- `docs/` — contexto del proyecto, datos con fuentes y guion de presentación.
- `scripts/` — pruebas y capturas con Playwright (servir `app/` en el puerto 8766 antes).

## Cómo funciona la app
- **Cuenta demo** `camila@demo.cl / demo1234`: datos de ejemplo fijos (lunes 7:37, Maipú, bus 401) para la demo guiada. No usa el mapa real. No tocar su guion sin avisar.
- **Cuentas nuevas**: modo real. Hora y día del teléfono, ubicación del GPS, mapa real, paraderos reales cercanos, planificador origen→destino (directo o con una combinación, caminata ≤ 800 m, combinación ≤ 250 m) y hora de salida = llegada − duración del plan − margen (justo +4, seguro +9, prueba +15 min).
- Cuentas, rutina y ubicación se guardan **solo en el navegador** (`localStorage`: `rp-accounts`, `rp-state:<email>`, `rp-session`). La contraseña se guarda como huella, no en texto.
- «Modo presentación» en la pestaña Más: simula bus irregular o sin GPS para mostrar el aviso «sal 6 min antes».

## Real vs. simulado
- **Real**: mapa, ubicación, paraderos, recorridos, tiempos entre paradas y frecuencias (GTFS DTPM V166, julio 2026), hora del teléfono.
- **Estimado/simulado**: la llegada «~X min» del paradero (se calcula con la frecuencia programada, no con GPS en vivo), patentes, saldos TNE/bip!QR. El GPS en vivo llegaría por la alianza con Red Movilidad.

## Flujo de trabajo
- Antes de cambiar algo grande, proponer el plan. Cambios chicos: hacerlos directo.
- Probar localmente: `cd app && python3 -m http.server 8766` y abrir http://localhost:8766 (o `python3 scripts/test_flujo_real.py`).
- Publicar: commit + push a `main` → Vercel despliega solo.
- Diseño: sistema visual de Red (rojo #EF3340, tipografía Nunito, tarjetas redondeadas). Colores oficiales de Metro en `METRO`.
