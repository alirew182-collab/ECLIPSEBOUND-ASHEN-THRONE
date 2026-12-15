# Art prompts

All painted art was generated locally with Animagine XL 4.0 by `tools/art/generate_local.py`, except
`bg/black_castle` (Z-Image-Turbo, earlier, on a free Hugging Face Space). The exact prompt, seed and model
of every image are in `generated.tsv`; this file explains how they are built so new images match.

## Portraits

- One seed per character; it never changes: Marcus 1101, Lira 2202, Elena 3303, Tower Keeper 4404,
  Kain 5505, Nexus 6606, Oracle 7707.
- The neutral portrait is text-to-image, 832x1216, 28 steps, CFG 5, Euler Ancestral.
- Every other emotion is an img2img pass over the neutral image with the same seed, strength 0.5,
  and only the expression tags changed. This keeps the face, hair and outfit the same.
- Prompt = character tags + expression tags + the common tail:
  `upper body, looking at viewer, simple background, white background, dark fantasy, masterpiece, high score, great score, absurdres`
- `tools/art_pipeline.py` removes the white background and scales the cut-out.

Emotions the dialogue uses (field `emotion` in `data/story_dialogues.json`): serious, neutral, sad,
surprised, happy, confident, scared, angry. A missing emotion falls back to the neutral face.

| Character | Emotions made | Character tags (start of the prompt) |
|---|---|---|
| elder_marcus | neutral, angry, happy, sad, scared, serious, surprised | old man, long white beard, grey hooded robe, gold trim, wooden staff |
| lira | neutral, confident, sad, surprised | young woman, short dark red hair, red eyes, scar on cheek, leather armor, red scarf, bow, quiver |
| merchant_elena | neutral, happy | woman, braided brown hair, green coat with pouches, ledger |
| tower_keeper | neutral, serious | armored knight, closed helmet, violet glowing visor, dark plate armor |
| kain | neutral, confident, serious | young man, black hair, blue scholar robe with silver clasps, holding a book |
| nexus | neutral, surprised | androgynous, white hair, glowing cyan eyes, grey robe, geometric glowing lines |
| oracle | neutral, sad, serious | old woman, long white hair, blindfold, worn golden robe, sun pendant |

## Backgrounds

1344x768, then scaled to 1280x720. No people, no text. Seeds: ashen_capital 12201, ashen_forest 12202,
sunken_ruins 12203, scar_desert 12204, iron_peaks 12205. Prompt = place tags (ruined gothic city with ash
and embers; dead forest with green light and fog; half-submerged temple with a teal glow; red desert with a
glowing fissure and giant bones; snowy peaks with abandoned mine scaffolding) + the common tail
`no humans, scenery, dark fantasy, solar eclipse, black sun, wide shot` + the quality tags.

## Rules

- Describe characters in our own words. Never name a franchise, artist, studio or existing character.
- Free tools only. Record model and seed of every new image in `generated.tsv`.
- Keep raw files in `tools/art/raw/` as WebP quality 95.
