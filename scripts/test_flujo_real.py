import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width":390,"height":844}, device_scale_factor=2, is_mobile=True, has_touch=True,
              geolocation={"latitude":-33.5105,"longitude":-70.7572}, permissions=["geolocation"])
        pg = await ctx.new_page(); errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
        async def nom(route):
            await route.fulfill(content_type="application/json", body=json.dumps([{"lat":"-33.4497","lon":"-70.6825","display_name":"Avenida Libertador Bernardo O'Higgins 3363, Estación Central, Santiago, Región Metropolitana, Chile"}]))
        await pg.route("**/nominatim.openstreetmap.org/**", nom)
        await pg.route("**/tile.openstreetmap.org/**", lambda r: r.abort())
        async def click(sel, w=400): await pg.locator(sel).first.click(); await pg.wait_for_timeout(w)
        async def shot(n): await pg.screenshot(path=f"/tmp/r-{n}.jpg", type="jpeg", quality=80)
        await pg.goto("http://localhost:8766/"); await pg.wait_for_timeout(2400)
        await click("text=Crear cuenta")
        await pg.fill("#s-name","Martín Prueba"); await pg.fill("#s-email","m@correo.cl"); await pg.fill("#s-pass","Prueba2026"); await pg.check("#s-terms")
        await click("button[type=submit]"); await click("text=Sí, estudio"); await click("button[type=submit]"); await click("text=Crear mi cuenta", 1500)
        await click("nav >> text=Inicio", 1500); await click("text=Usar mi ubicación", 1500); await shot("inicio")
        print("INICIO:", (await pg.locator(".screen").inner_text())[:400].replace("\n"," / "))
        await click("[data-page=rstop]", 900); await shot("stop"); print("STOP:", (await pg.locator(".screen").inner_text())[:300].replace("\n"," / "))
        await click(".back"); await click("nav >> text=Mi Rutina"); await click("text=+ Agregar primer viaje", 900)
        await click("text=Usar mi ubicación", 1200)
        await pg.fill("#g-d","Alameda 3363"); await click("[data-act=geo][data-w=d]", 900); await click("[data-act=geopick]", 1500)
        await shot("plan"); print("PLAN:", (await pg.locator("#plan-box").inner_text()).replace("\n"," / "))
        await pg.fill("#f-dest","Universidad"); await pg.locator("#newform button:text-is('Lu')").click(); await pg.fill("#f-note","Taller")
        await pg.locator("#newform button[type=submit]").click(); await pg.wait_for_timeout(800); await shot("saved")
        print("SAVED:", (await pg.locator(".screen").inner_text())[:300].replace("\n"," / "))
        await click("text=Ver detalle y rango de llegada", 1200); await shot("detail")
        print("DETAIL:", (await pg.locator(".screen").inner_text())[:500].replace("\n"," / "))
        await pg.reload(); await pg.wait_for_timeout(2500); await click("nav >> text=Mi Rutina", 800); print("RELOAD ok:", "Universidad" in await pg.locator(".screen").inner_text())
        await click("nav >> text=Planifica", 1200); await shot("planifica")
        print("errors", errs)
asyncio.run(main())
