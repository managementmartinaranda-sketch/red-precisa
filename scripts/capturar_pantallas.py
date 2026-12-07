import asyncio, os
from playwright.async_api import async_playwright
OUT="assets/pantallas/"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width":390,"height":844}, device_scale_factor=3, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
        async def shot(name, wait=250):
            await pg.wait_for_timeout(wait)
            await pg.screenshot(path=f"{OUT}{name}.jpg", type="jpeg", quality=92)
        async def click(sel, wait=350): await pg.locator(sel).first.click(); await pg.wait_for_timeout(wait)
        async def scroll(y): await pg.locator(".screen").evaluate(f"e => e.scrollTop = {y}"); await pg.wait_for_timeout(150)
        await pg.goto("http://localhost:8766/"); await pg.wait_for_timeout(2600)
        await click("text=Iniciar sesión"); await pg.fill("#l-email","camila@demo.cl"); await pg.fill("#l-pass","demo1234"); await click("button[type=submit]", 3400)
        # 1 Mi Rutina
        await click("nav >> text=Mi Rutina"); await shot("1-mi-rutina-a-hora-de-salida")
        await scroll(9999); await shot("1-mi-rutina-b-rutina-detectada-tne")
        await scroll(0); await click("text=Semana"); await shot("1-mi-rutina-c-semana")
        await click("text=+ Viaje")
        for d in ["Lu","Mi","Vi"]: await pg.locator(f"#newform button:text-is('{d}')").click()
        await pg.fill("#f-time","08:30"); await pg.fill("#f-note","Taller de Diseño"); await shot("1-mi-rutina-d-guardar-viaje")
        await click(".back")
        # 2 Margen
        await click("nav >> text=Mi Rutina"); await click("button[data-v=hoy]")
        await click("button:has-text('Tengo prueba')"); await shot("2-margen-a-tengo-prueba")
        await click("button:has-text('Llegar seguro')")
        await click("text=Ver detalle y rango de llegada"); await shot("2-margen-b-rango-de-llegada")
        await click(".back")
        # 3 Aviso
        await pg.evaluate("RP_DEMO.scenario('irregular')"); await shot("3-aviso-a-notificacion-sal-antes", 400)
        await pg.wait_for_timeout(5200); await click("nav >> text=Inicio", 300); await click("nav >> text=Mi Rutina"); await shot("3-aviso-b-mi-rutina-ajustada")
        # 4 Paradero (irregular)
        await click("nav >> text=Inicio"); await scroll(330); await click("text=Pajaritos / 5 de Abril"); await shot("4-paradero-a-confianza-y-causa")
        await pg.evaluate("RP_DEMO.scenario('sindatos')"); await click("nav >> text=Inicio"); await scroll(330); await click("text=Pajaritos / 5 de Abril"); await shot("4-paradero-b-senal-debil")
        await pg.evaluate("RP_DEMO.scenario('normal')")
        # 5 Pasó tu bus
        await click("nav >> text=Inicio"); await scroll(330); await click("text=Pajaritos / 5 de Abril")
        await click(".li >> nth=0"); await scroll(9999); await shot("5-paso-tu-bus-a-reportar")
        await click("button:has-text('Pasó lleno')", 600); await shot("5-paso-tu-bus-b-reporte-enviado")
        await pg.wait_for_timeout(3000)
        # 6 Red Campus
        await click("nav >> text=Billetera"); await click("text=Ganar y canjear puntos"); await shot("6-red-campus-a-puntos")
        await scroll(9999); await shot("6-red-campus-b-canjes")
        await click("button:has-text('100 pts')", 600); await shot("6-red-campus-c-canje-viaje-tne")
        print("errors", errs)
asyncio.run(main())
