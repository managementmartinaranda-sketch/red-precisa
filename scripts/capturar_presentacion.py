# Capturas de la app actual (modo real) para la presentación.
# Requiere: pip install playwright  ·  usa el Chrome instalado (channel="chrome").
# Servir app/ en el puerto 8766 antes:  cd app && python3 -m http.server 8766
# Simula lunes 7:35, estudiante en Plaza de Maipú que va a Providencia (sin direcciones de instituciones).
import asyncio, json, datetime, os
from playwright.async_api import async_playwright

OUT = "assets/presentacion/"
DEST = {"lat": "-33.4290", "lon": "-70.6205", "display_name": "Avenida Providencia 1208, Providencia, Santiago, Región Metropolitana, Chile"}

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(channel="chrome")
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True,
                                  geolocation={"latitude": -33.5105, "longitude": -70.7572}, permissions=["geolocation"], locale="es-CL")
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.clock.install(time=datetime.datetime(2027, 3, 8, 7, 35))
        await pg.route("**/nominatim.openstreetmap.org/**", lambda r: r.fulfill(content_type="application/json", body=json.dumps([DEST])))

        async def shot(name, wait=300):
            await pg.wait_for_timeout(wait); await pg.screenshot(path=f"{OUT}{name}.jpg", type="jpeg", quality=90); print("✓", name)
        async def click(sel, wait=400): await pg.locator(sel).first.click(); await pg.wait_for_timeout(wait)
        async def scroll_to(sel, off=70): await pg.evaluate(f"""() => {{ const s = document.querySelector('.screen'), e = document.querySelector({json.dumps(sel)}); s.scrollTop = e.getBoundingClientRect().top - s.getBoundingClientRect().top + s.scrollTop - {off}; }}"""); await pg.wait_for_timeout(250)
        async def scroll(y): await pg.locator(".screen").evaluate(f"e => e.scrollTop = {y}"); await pg.wait_for_timeout(250)

        await pg.goto("http://localhost:8766/"); await pg.wait_for_timeout(2800)
        # Sin cuenta: Planifica con datos reales
        await click("text=Explorar sin cuenta", 1500)
        await click("nav >> text=Planifica", 600); await click("text=Usar mi ubicación", 800)
        await pg.fill("#g-d", "Av. Providencia 1208"); await click("[data-act=geo][data-w=d]", 600); await click("[data-act=geopick]", 2500)
        await scroll_to("#plan-box", 40); await shot("01-planifica-alternativas")
        await scroll_to("#plan-box .steps", 60); await shot("02-planifica-pasos")
        await click("text=Guardar en Mi Rutina", 600); await shot("03-registro-al-guardar")
        # Registro y guardar
        await pg.fill("#s-name", "Martina Pérez"); await pg.fill("#s-email", "martina@correo.test"); await pg.fill("#s-pass", "Prueba2026"); await pg.check("#s-terms")
        await click("button[type=submit]"); await click("text=Sí, estudio"); await click("button[type=submit]"); await click("text=Crear mi cuenta", 1500)
        await pg.fill("#f-dest", "Universidad"); await pg.fill("#f-note", "Taller de Diseño"); await pg.fill("#f-time", "08:30")
        await shot("04-guardar-en-mi-rutina")
        await click("#newform button[type=submit]", 500); await shot("05-mi-rutina-sal-a-las", 200)
        await click("button:has-text('Tengo prueba')", 500); await shot("06-margen-tengo-prueba")
        await click("button:has-text('Llegar seguro')", 300)
        await pg.locator("h2:has-text('Mis viajes')").evaluate("e => e.scrollIntoView({block: 'start'})"); await pg.wait_for_timeout(250); await shot("07-mis-viajes-editar")
        await scroll(0)
        await click("text=Ver detalle y rango de llegada", 2500); await shot("08-detalle-recorrido")
        await scroll(9999); await shot("09-rango-de-llegada")
        # Simulación
        await click("text=Simular este viaje", 2500)
        await click("[data-act=simspeed][data-v='120']", 100); await click("[data-act=simplay]", 9000); await shot("10-simulacion-en-viaje", 0)
        await pg.wait_for_timeout(25000); await shot("11-simulacion-llegada")
        await scroll(9999); await shot("12-simulacion-300-dias")
        await click(".back", 300); await click(".back", 300)
        # Aviso
        await click("nav >> text=Mi Rutina", 300)
        await pg.evaluate("() => { const b = document.createElement('button'); b.dataset.act = 'testaviso'; document.querySelector('#phone').appendChild(b); b.click(); }")
        await shot("13-aviso-sal-a-las", 700)
        await pg.wait_for_timeout(6500)
        # Inicio, paradero, Red Campus
        await click("nav >> text=Inicio", 3000); await shot("14-inicio-mapa-buses")
        await scroll_to(".map", 10); await pg.wait_for_timeout(1500); await shot("15-inicio-paraderos")
        await click("[data-page=rstop]", 2500); await shot("16-paradero-real")
        await click("nav >> text=Billetera"); await click("text=Ganar y canjear puntos"); await shot("17-red-campus")
        print("errores:", errs)
        await b.close()

asyncio.run(main())
