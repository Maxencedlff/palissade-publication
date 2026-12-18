# Usage : python3 filmer.py <url> <nom> <indice de niveau | survie> <secondes> <light|dark>
# Enregistre une vraie partie en 1080x1920 (capture d'écran continue du navigateur) et note les moments forts.
import asyncio, base64, json, sys, os
from playwright.async_api import async_playwright
URL, NAME, MODE, SECONDS, SCHEME = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5]
# Les images vont dans le dossier courant (prévoir un dossier temporaire : plusieurs milliers de JPEG).
OUT = os.path.join(os.getcwd(), NAME); os.makedirs(OUT, exist_ok=True)
# Atelier modeste : la horde doit vraiment approcher de la palissade pour que la vidéo ait du suspense.
ATELIER = json.loads(os.environ.get("ATELIER", '{"bourse":10,"palissade":12,"frondes":10,"butin":9,"recrues":2}'))
SAVE = json.dumps({"version":1,"stones":0,"workshop":ATELIER,
  "unlocked":10,"best":{},"stars":{},"runs":40,"survival":0,"tips":["tap","buy","merge","power","drag"],"daily":{"day":"2099-01-01","streak":1}})
AUTO = """
(() => {
  const app = window.palissade; const log = window.__log = [];
  const t0 = performance.now(); const now = () => (performance.now() - t0) / 1000;
  setInterval(() => {
    const b = app.battle; if (!b || b.isOver || app.paused) return;
    const choice = document.getElementById('screen-choice');
    if (!choice.hidden) { if (!window.__choiceAt) window.__choiceAt = now();
      if (now() - window.__choiceAt > 1.2) { document.querySelector('.choice').click(); window.__choiceAt = 0; } return; }
    // un vrai joueur : achats réguliers, éboulis quand la horde est proche
    const near = b.enemies.filter(e => e.y > b.wallY * 0.45).length;
    if (b.powerReady && near > (window.__powerNear || 10)) { b.usePower(); log.push({t: now(), type: 'power', near}); }
    const opts = ['frondeur','baliste','mortier','degats','cadence'].filter(k => b.canBuy(k)).sort((x,y)=>b.price(x)-b.price(y));
    if (opts.length && Math.random() < 0.35) b.buy(opts[0]);
    if (b.wall.hp < b.wall.max * 0.35 && b.canBuy('reparer')) b.buy('reparer');
  }, 150);
  setInterval(() => { // le doigt : une pierre sur le front de la horde
    const b = app.battle; if (!b || b.isOver || app.paused || b.phase === 'choice' || !b.enemies.length) return;
    const e = b.enemies.reduce((a, c) => (c.y > a.y ? c : a)); b.tap(e.x + (Math.random()-0.5)*14, e.y - 4);
  }, 320);
  const drain = app.battle.drainEvents.bind(app.battle);
})();
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--mute-audio"])
        ctx = await b.new_context(viewport={"width":1080,"height":1920}, device_scale_factor=1, color_scheme=SCHEME)
        await ctx.add_init_script(f"localStorage.setItem('palissade.save', {json.dumps(SAVE)})")
        # Téléphone de 360 x 640 agrandi 3 fois : image nette en 1080 x 1920 sans changer la mise en page
        await ctx.add_init_script("document.addEventListener('DOMContentLoaded', () => { document.documentElement.style.zoom = 3; })")
        page = await ctx.new_page()
        await page.goto(URL + "?essai"); await page.wait_for_timeout(400)
        if MODE == "survie": await page.click("#survival-list .row")
        else: await page.evaluate(f"palissade.selected = {int(MODE)}")
        await page.click("#btn-play"); await page.wait_for_timeout(100)
        # repère les événements du jeu (fusions, séries) sans rien changer à la partie
        await page.evaluate("""() => { const app = window.palissade; window.__ev = []; const t0 = performance.now();
          const orig = app.battle.drainEvents.bind(app.battle);
          app.battle.drainEvents = () => { const ev = orig(); for (const e of ev) if (e.type==='merge'||e.type==='combo'||e.type==='wave'||e.type==='power') window.__ev.push({t:(performance.now()-t0)/1000,type:e.type,rank:e.rank,count:e.count,index:e.index}); return ev; }; }""")
        await page.evaluate(AUTO)
        cdp = await ctx.new_cdp_session(page)
        frames = []
        def on_frame(params):
            frames.append((params["metadata"]["timestamp"], params["data"]))
            asyncio.ensure_future(cdp.send("Page.screencastFrameAck", {"sessionId": params["sessionId"]}))
        cdp.on("Page.screencastFrame", on_frame)
        await cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 88, "maxWidth": 1080, "maxHeight": 1920})
        t_start = None
        await page.wait_for_timeout(int(SECONDS * 1000))
        await cdp.send("Page.stopScreencast")
        ev = await page.evaluate("window.__ev")
        state = await page.evaluate("({k: palissade.battle.kills, w: palissade.battle.wavesCleared, over: palissade.battle.isOver})")
        await b.close()
    frames.sort(key=lambda f: f[0])
    t0 = frames[0][0]
    lines = []
    for i, (ts, data) in enumerate(frames):
        fn = os.path.join(OUT, f"f{i:05d}.jpg")
        open(fn, "wb").write(base64.b64decode(data))
        dur = max(0.001, (frames[i+1][0] - ts) if i + 1 < len(frames) else 0.033)
        lines.append(f"file '{fn}'\nduration {dur:.4f}")
    open(os.path.join(OUT, "concat.txt"), "w").write("\n".join(lines))
    json.dump({"events": ev, "frames": len(frames), "span": frames[-1][0]-t0, "state": state}, open(os.path.join(OUT, "info.json"), "w"))
    print(NAME, "images", len(frames), "durée", round(frames[-1][0]-t0, 1), "s", state, "événements", len(ev))
asyncio.run(main())
