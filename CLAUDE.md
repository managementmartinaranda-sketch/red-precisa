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
- `app/` — sitio estático que se publica en Vercel. El `vercel.json` de la raíz publica `app/` (outputDirectory) por si el Root Directory de Vercel quedó en la raíz; si es `app`, usa `app/vercel.json`. Mantener ambos iguales.
  - `index.html`: toda la app (HTML + CSS + JS vanilla en un IIFE). Estado `S`, `render()` reconstruye `#phone`, acciones con `data-act`, páginas apiladas en `PAGES`.
  - `rp-data.json`: paraderos, recorridos, tiempos entre paradas y frecuencias del **GTFS oficial DTPM** (generado por `data/gtfs/build.py`).
  - `rp-shapes.json`: trazado por calle de cada recorrido (shapes.txt simplificado) y el punto donde cae cada paradero. Lo genera el mismo `build.py`.
  - `leaflet.js` / `leaflet.css`: mapa (teselas OpenStreetMap; CARTO dejó de servir sin API key). Búsqueda de direcciones: Nominatim.
- `data/gtfs/build.py` — regenera `app/rp-data.json` y `app/rp-shapes.json` desde un GTFS descomprimido: `python3 data/gtfs/build.py ruta/al/gtfs`. Metro y tren no traen `frequencies.txt`: la frecuencia se saca de los horarios viaje a viaje y se usa el viaje que para en todas las estaciones. Si cambian los datos, los viajes guardados se recalculan solos (versión en `t.v`).
- `assets/` — logo (SVG/PNG) y pantallas para la presentación.
- `docs/` — contexto del proyecto, datos con fuentes y guion de presentación.
- `scripts/` — pruebas y capturas con Playwright (servir `app/` en el puerto 8766 antes). `capturar_presentacion.py` regenera las 17 pantallas de `assets/presentacion/` (modo real, lunes 7:35); ahí también está el QR a https://red-precisa.vercel.app.

## Cómo funciona la app
- **Cuenta demo** `camila@demo.cl / demo1234`: datos de ejemplo fijos (lunes 7:37, Maipú, bus 401) para la demo guiada. No usa el mapa real. No tocar su guion sin avisar.
- **Cuentas nuevas**: modo real. Hora y día del teléfono, ubicación del GPS, mapa real, paraderos reales cercanos, planificador **Metro + micro** origen→destino (`REAL.plans`, RAPTOR por rondas con frecuencias: hasta 2 combinaciones, caminata ≤ 800 m, combinación ≤ 300 m; muestra hasta 3 alternativas y **se guarda en Mi Rutina exactamente la que eligió la persona**) y hora de salida **simulada**: se simulan 300 días del viaje (Monte Carlo) y se elige la salida más tardía que llega a tiempo el 70 % (justo), 90 % (seguro) o 97 % (prueba) de las veces. El «X de cada 10» que se muestra es calculado.
- **Planifica** (modo real): Desde/Hasta + «Salir ahora / Llegar a las…» → alternativas → «Guardar en Mi Rutina» abre la página `guardar` (nombre, días Lu–Vi por defecto, hora). «+ Agregar viaje» lleva a Planifica. El formulario largo (`realForm`) queda solo para **Editar**.
- **Sin cuenta** («Explorar sin cuenta») usa el modo real; al guardar pide crear cuenta y vuelve al viaje planificado (`AUTH.pendingSave`).
- **Cuentas reales no ven datos de la demo**: alertas solo de tus líneas (sin feed real: lo dice), Compartir comparte tu próximo viaje (Web Share / portapapeles), Reportes muestra solo los tuyos.
- **Margen** (justo/seguro/prueba) vale para todos los viajes; «Tengo prueba» por día sigue en Semana.
- **Avisos**: 10 min antes y al momento de salir, como notificación del navegador (si hay permiso, se pide al activar Mi Rutina) y aviso dentro de la app. Solo con la app abierta (no hay servidor de push). «Probar un aviso» en Avisos sirve para la presentación.
- **Mis viajes** (Mi Rutina → Hoy): cada viaje guardado en varios días es una rutina (`t.g`); se puede **Editar** (formulario precargado, reemplaza la rutina) o **Eliminar**. No aparece en la cuenta demo.
- **Buses en el mapa**: se mueven por su trazado según la frecuencia y los tiempos del GTFS (horario, no GPS).
- **Simular viaje** (detalle del viaje → «Simular este viaje»): reproduce un día con el reloj acelerado (caminata, espera, bus, llegada), «Otro día» sortea otro y muestra el histograma de los 300 días.
- Cuentas, rutina y ubicación se guardan **solo en el navegador** (`localStorage`: `rp-accounts`, `rp-state:<email>`, `rp-session`). La contraseña se guarda como huella, no en texto.
- «Modo presentación» en la pestaña Más: simula bus irregular o sin GPS para mostrar el aviso «sal 6 min antes».

## Real vs. simulado
- **Real**: mapa, ubicación, paraderos, recorridos, tiempos entre paradas y frecuencias (GTFS DTPM V166, julio 2026), hora del teléfono.
- **Estimado/simulado**: la llegada «~X min» del paradero y la posición de los buses (frecuencia programada, no GPS en vivo); la variación día a día de la simulación (modelo estimado: irregularidad del bus σ≈35 % de la frecuencia hasta 6 min, tráfico ±8–9 %, caminata ±10 %, Metro casi fijo; parámetros en `REAL.run`); patentes, saldos TNE/bip!QR. El GPS en vivo llegaría por la alianza con Red Movilidad.

## Flujo de trabajo
- Antes de cambiar algo grande, proponer el plan. Cambios chicos: hacerlos directo.
- Probar localmente: `cd app && python3 -m http.server 8766` y abrir http://localhost:8766 (o `python3 scripts/test_flujo_real.py`).
- Publicar: commit + push a `main` → Vercel despliega solo.
- Diseño: sistema visual de Red (rojo #EF3340, tipografía Nunito, tarjetas redondeadas). Colores oficiales de Metro en `METRO`.
