"""Generate the game's portraits and backgrounds locally with Animagine XL 4.0 (free, offline).

Runs on an 8 GB NVIDIA GPU (fp16 + model CPU offload). Not a game dependency: it needs its own
environment with torch (CUDA) and diffusers, for example:

    python -m venv artgen && artgen\\Scripts\\pip install torch --index-url https://download.pytorch.org/whl/cu128
    artgen\\Scripts\\pip install diffusers transformers accelerate safetensors pillow
    artgen\\Scripts\\python tools/art/generate_local.py --model <folder with cagliostrolab/animagine-xl-4.0>

Model license: CreativeML Open RAIL++-M (outputs may be used commercially within its use restrictions).

Each character keeps one seed. The neutral portrait is generated from text; every other emotion is an
img2img pass over the neutral one with only the expression tags changed, so the face and outfit stay
the same. Raw images go to tools/art/raw/, one row per image is written to tools/art/generated.tsv,
then ``python tools/art_pipeline.py`` cuts the white background and writes assets/art.
"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, "tools", "art", "raw")
TSV = os.path.join(ROOT, "tools", "art", "generated.tsv")
MODEL_ID = "animagine-xl-4.0"

QUALITY = "masterpiece, high score, great score, absurdres"
NEGATIVE = ("lowres, bad anatomy, bad hands, text, error, missing finger, extra digits, fewer digits, cropped, "
            "worst quality, low quality, low score, bad score, average score, signature, watermark, username, "
            "blurry, multiple views, nsfw, frame, border")
PORTRAIT_TAIL = "upper body, looking at viewer, simple background, white background, dark fantasy, " + QUALITY

EXPRESSIONS = {
    "neutral": "calm, closed mouth",
    "happy": "smile, open mouth, happy",
    "sad": "sad, frown, closed mouth",
    "serious": "serious, closed mouth, furrowed brow",
    "surprised": "surprised, open mouth, wide-eyed",
    "scared": "scared, sweat, wide-eyed, open mouth",
    "angry": "angry, shouting, open mouth, v-shaped eyebrows",
    "confident": "smirk, confident, smug",
}

# character id -> (seed, identity tags, emotions the dialogues use besides neutral)
CHARACTERS = {
    # the hero, for the saga cover (not shown in game: the player is the hero)
    "kairen": (1401, "1boy, solo, adult male, 27 years old, dark hair, messy hair, grey eyes, scar on cheek, stubble, "
               "ash grey long coat, leather armor, holding sword, dark red ribbon tied on sword hilt, ash particles, "
               "serious, looking at viewer", ["serious"]),
    "elder_marcus": (1101, "1boy, solo, old man, long beard, white beard, white hair, wrinkled skin, kind eyes, "
                     "grey hooded robe, gold trim, holding staff, wooden staff",
                     ["happy", "sad", "serious", "surprised", "scared", "angry"]),
    "merchant_elena": (3303, "1girl, solo, mature female, brown hair, braided hair, single braid, green eyes, "
                       "green coat, belt pouch, holding book", ["happy"]),
    "lira": (2202, "1girl, solo, young woman, short hair, dark red hair, red eyes, scar on cheek, leather armor, "
             "red scarf, bow \\(weapon\\), quiver", ["surprised", "sad", "confident"]),
    "tower_keeper": (4404, "1other, solo, full armor, helmet, no face, dark purple armor, plate armor, glowing visor, "
                     "purple light, cape", ["serious"]),
    "kain": (5505, "1boy, solo, adult male, black hair, short hair, blue eyes, thin smile, blue robe, silver trim, "
             "scholar, holding book, closed book", ["confident", "serious"]),
    "nexus": (6606, "1other, solo, androgynous, pale skin, white hair, medium hair, glowing eyes, aqua eyes, grey robe, "
              "glowing tattoo, geometric pattern", ["surprised"]),
    "oracle": (7707, "1girl, solo, old woman, long hair, white hair, blindfold, white blindfold, golden robe, "
               "worn clothes, necklace, sun pendant", ["sad", "serious"]),
}

# 0.13: the people of the Tower (appearance from data/characters.json)
CHARACTERS.update({
    "odran": (1231, "1boy, solo, old man, bald, stubble, grey stubble, wide face, grey eyes, kind eyes, "
              "grey coat, long coat, brass buttons, scarf", ["serious"]),
    "brannoch": (1202, "1boy, solo, mature male, middle-aged, short grey hair, missing ear, scar, metal teeth, "
                 "muscular, sleeveless tunic, leather bracers, sword on back", ["angry"]),
    "tamsin": (1203, "1girl, solo, old woman, very old, hunched, white hair, hair bun, brown skin, wrinkled skin, "
               "green shawl, holding basket, wicker basket, leaves", ["happy"]),
    "hollin": (1204, "1boy, solo, old man, white hair, hair net, tan skin, weathered face, navy coat, sailor, "
               "holding hook, boat hook, rope", ["serious"]),
    "saelis": (1205, "1girl, solo, adult woman, short hair, red hair, amber eyes, burn scar, scarred arms, "
               "leather apron, rolled sleeves, goggles on head, glowing rune", ["happy"]),
    "aurel": (1206, "1boy, solo, old man, bald, smooth skin, glossy skin, glowing eyes, orange eyes, "
              "white robe, holding candle, candlelight, fire", ["sad"]),
    "dara": (1207, "1girl, solo, adult woman, short hair, ash grey hair, scar across eyebrow, grey eyes, "
             "grey leather armor, knife sheath", ["happy", "serious"]),
    "vey": (1208, "1boy, solo, old man, long white hair, blind, white eyes, ink stains, black robe, holding quill, "
            "scroll", ["serious"]),
    "ysolde": (1209, "1girl, solo, mature female, black hair, hair tied back, monocle, brass eyepiece, "
               "ink stains on cheek, brown coat, many pockets, rolled map", ["happy"]),
    "corvin": (1210, "1boy, solo, mature male, tall, black hair, grey hair at temples, gentle smile, golden eyes, "
               "white coat, gold trim, high collar, sword at hip", ["serious"]),
    "ivo": (1211, "1boy, solo, young man, thin, messy dark red hair, red eyes, sunburn, freckles, "
            "diving suit, brand on hand, rope", ["sad"]),
    "nadira": (1212, "1girl, solo, adult woman, dark skin, black hair, long hair, gold earrings, loose veil, "
               "desert clothes, two spears, golden eyes", ["happy"]),
    "hask": (1213, "1boy, solo, mature male, huge, broad shoulders, buzz cut, beard, stone grey plate armor, "
             "heavy armor, tower shield", ["serious"]),
    "mirela": (1214, "1girl, solo, old woman, grey hair, hair bun, stern, ink on cheek, black dress, high collar, "
               "holding ledger, quill behind ear", ["angry"]),
})

# 0.14: the saga's people (appearance from books/eclipsebound-saga/STORY_BIBLE.md, section 2)
CHARACTERS.update({
    "gravedigger_tam": (1301, "1boy, solo, old man, tall, thin, stooped, grey stubble, sunken eyes, leather apron, "
                        "clay dust on hands, holding shovel", ["sad"]),
    "sister_adeline": (1302, "1girl, solo, mature female, short black hair, brown eyes, grey nun robe, hood down, "
                       "burn scars on fingers, holding lantern", ["happy"]),
    "captain_roin": (1303, "1boy, solo, mature male, scar across nose, short brown hair, stubble, brigandine armor, "
                     "holding halberd, guard captain", ["angry"]),
    "urchin_pip": (1304, "1boy, solo, child, freckles, messy orange hair, oversized flat cap, ragged shirt, grin, "
                   "holding letter", ["surprised"]),
    "ranger_orsa": (1305, "1girl, solo, adult woman, long ash grey braid, grey eyes, wolf pelt cloak, short bow, "
                    "forest ranger, calm", ["serious"]),
    "diver_maeve": (1306, "1girl, solo, young woman, buzz cut, wave tattoo on neck, teal eyes, dark leather diving suit, "
                    "smirk", ["sad"]),
    "caravan_zara": (1307, "1girl, solo, mature female, dark skin, eyepatch, chainmail scarf, desert clothes, "
                     "gold earring, confident", ["happy"]),
    "smith_helga": (1308, "1girl, solo, old woman, muscular, long grey braids, leather apron, burn scars, "
                    "holding hammer, blacksmith", ["angry"]),
    "sir_walter": (1309, "1boy, solo, old man, long white beard, rusty plate armor, tattered cape, holding sword, "
                   "knight, tired eyes", ["serious"]),
    "tobin": (1310, "1boy, solo, young man, stocky, short red beard, red hair, green tunic, holding axe, "
              "leaf brooch", ["happy"]),
    "petra": (1311, "1girl, solo, mature female, round glasses, brown hair in bun, dark blue uniform, "
              "holding clipboard, stern", ["serious"]),
    "gideon": (1312, "1boy, solo, middle-aged man, one arm, missing arm, grey hair, pipe in mouth, "
               "worn coat, retired adventurer", ["sad"]),
    "wen": (1313, "1boy, solo, young man, white hair, pale blue eyes, slim, light armor, thin sword, "
            "melancholic", ["serious"]),
    "ilsabet": (1314, "1girl, solo, young woman, dark skin, black curly hair, scar on lips, choir robe, "
                "torn sleeves, mischievous smile", ["happy"]),
    "oswin": (1315, "1boy, solo, teenage boy, short brown hair, freckles, bronze badge, porter clothes, "
              "eager expression, backpack", ["surprised"]),
    "juno": (1316, "1girl, solo, young woman, short blonde hair, goggles on head, flight jacket, scarf in wind, "
             "kite harness, fearless", ["happy"]),
    "twins_kest": (1317, "1boy, 1girl, twins, siblings, matching black hair, red eyes, black assassin clothes, "
                   "daggers, cold expression, side by side", ["confident"]),
})

BG_TAIL = "no humans, scenery, dark fantasy, solar eclipse, black sun, wide shot, " + QUALITY
BACKGROUNDS = {
    "ashen_capital": (12201, "ruins, gothic architecture, city, ash, grey sky, broken spire, cobblestone, plaza, embers"),
    "ashen_forest": (12202, "forest, dead tree, bare tree, falling leaves, ash, dirt road, green light, fog"),
    "sunken_ruins": (12203, "ruins, temple, partially submerged, water, broken pillar, teal glow, mist"),
    "scar_desert": (12204, "desert, red sand, giant crack, glowing fissure, giant skeleton, bones, sandstorm"),
    "iron_peaks": (12205, "mountains, snow, rocky peaks, abandoned mine, wooden scaffolding, cold wind, clouds"),
}

# 0.13: one painting per Tower stratum (data/tower/strata.json -> backdrop "tower_<id>")
TOWER_TAIL = "no humans, scenery, indoors, inside a giant tower, dark fantasy, wide shot, " + QUALITY
BACKGROUNDS.update({
    "tower_threshold": (13301, "stone hall, registry office, long wooden counters, ledgers, lanterns, staircase, "
                        "purple light, dust"),
    "tower_grey_orchard": (13302, "indoor orchard, grey trees, bark ceiling, roots, pale fruit, mist, green light"),
    "tower_drowned_stair": (13303, "flooded staircase, sea water, stone stairs, boats, ropes, teal glow, waves"),
    "tower_clockless_city": (13304, "city inside a building, stopped clocks, clock tower, narrow streets, "
                             "ceiling far above, dim lamps"),
    "tower_ember_reach": (13305, "glass furnaces, molten glass, glowing kilns, chimneys, orange light, heat haze"),
    "tower_hanging_isles": (13306, "floating rocks, chains, open sky, clouds, silk bridges, kites, wind"),
    "tower_archive_of_ash": (13307, "burnt library, endless bookshelves, ash, floating embers, scorched books"),
    "tower_inverted_kingdom": (13308, "upside-down castle, throne room on the ceiling, hanging towers, "
                               "chandeliers, banners, surreal"),
    "tower_hollow_choir": (13309, "empty cathedral, pillars, organ pipes, faint light rays, echo, cold blue light"),
    "tower_unwritten": (13310, "white void, unfinished architecture, floating stairs, blank pages, sketch lines, "
                        "abstract"),
})


def load_pipes(model):
    import torch
    from diffusers import EulerAncestralDiscreteScheduler, StableDiffusionXLImg2ImgPipeline, StableDiffusionXLPipeline

    txt = StableDiffusionXLPipeline.from_pretrained(model, torch_dtype=torch.float16, use_safetensors=True)
    txt.scheduler = EulerAncestralDiscreteScheduler.from_config(txt.scheduler.config)
    txt.enable_model_cpu_offload()
    img = StableDiffusionXLImg2ImgPipeline(**txt.components)
    img.enable_model_cpu_offload()
    return txt, img


def generator(seed):
    import torch
    return torch.Generator("cpu").manual_seed(seed)


def append_row(asset, path, seed, prompt):
    rel = os.path.relpath(path, ROOT).replace("\\", "/")
    rows = open(TSV, encoding="utf-8").read().splitlines() if os.path.exists(TSV) else []
    rows = [r for r in rows if not r.startswith(asset + "\t")]
    rows.append("\t".join((asset, rel, MODEL_ID, str(seed), prompt)))
    with open(TSV, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(rows) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, help="folder with the diffusers-format Animagine XL 4.0")
    ap.add_argument("--only", nargs="*", help="character ids or bg names to (re)generate")
    ap.add_argument("--steps", type=int, default=28)
    ap.add_argument("--cfg", type=float, default=5.0)
    ap.add_argument("--strength", type=float, default=0.5, help="img2img strength for emotions")
    args = ap.parse_args()
    os.makedirs(RAW, exist_ok=True)
    txt, img = load_pipes(args.model)
    for cid, (seed, identity, emotions) in CHARACTERS.items():
        if args.only and cid not in args.only:
            continue
        prompt = f"{identity}, {EXPRESSIONS['neutral']}, {PORTRAIT_TAIL}"
        base = txt(prompt, negative_prompt=NEGATIVE, width=832, height=1216, guidance_scale=args.cfg,
                   num_inference_steps=args.steps, generator=generator(seed)).images[0]
        path = os.path.join(RAW, f"portrait__{cid}_neutral.webp")
        base.save(path, quality=95, method=6)
        append_row(f"portrait/{cid}_neutral", path, seed, prompt)
        print("saved", path, flush=True)
        for emo in emotions:
            prompt = f"{identity}, {EXPRESSIONS[emo]}, {PORTRAIT_TAIL}"
            out = img(prompt, image=base, negative_prompt=NEGATIVE, strength=args.strength,
                      guidance_scale=args.cfg, num_inference_steps=args.steps, generator=generator(seed)).images[0]
            path = os.path.join(RAW, f"portrait__{cid}_{emo}.webp")
            out.save(path, quality=95, method=6)
            append_row(f"portrait/{cid}_{emo}", path, seed, f"img2img from neutral, strength {args.strength}: {prompt}")
            print("saved", path, flush=True)
    for name, (seed, tags) in BACKGROUNDS.items():
        if args.only and name not in args.only:
            continue
        prompt = f"{tags}, {TOWER_TAIL if name.startswith('tower_') else BG_TAIL}"
        out = txt(prompt, negative_prompt=NEGATIVE, width=1344, height=768, guidance_scale=args.cfg,
                  num_inference_steps=args.steps, generator=generator(seed)).images[0]
        path = os.path.join(RAW, f"bg__{name}.webp")
        out.save(path, quality=95, method=6)
        append_row(f"bg/{name}", path, seed, prompt)
        print("saved", path, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
