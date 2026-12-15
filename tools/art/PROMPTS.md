# Art prompts still to generate

Each character keeps one seed for every emotion, so the face stays the same. The Marcus prompts in
`generated.tsv` are the template: same style sentence, same white background, only the person and
the expression change. Emotions the dialogue uses: serious (9 lines), neutral (6), sad (3), surprised (3), happy (2),
confident (2), scared (1), angry (1), counted in `data/story_dialogues.json`, field `emotion`.

Style sentence (end of every portrait prompt):
`Japanese anime game art, clean line art, soft cel shading, dark fantasy. Plain solid white background, character centered, nothing else in the image.`

| Asset | Seed | Person (start of the prompt) |
|---|---|---|
| portrait/lira_* | 2202 | Anime visual novel character sprite. Upper body of a young huntress in her twenties, short dark red hair, sharp determined eyes, scarred leather armour with a crimson scarf, a short bow on her back. |
| portrait/merchant_elena_* | 3303 | Anime visual novel character sprite. Upper body of a shrewd merchant woman in her thirties, braided chestnut hair, green travelling coat with many pouches, a ledger in one hand. |
| portrait/tower_keeper_* | 4404 | Anime visual novel character sprite. Upper body of a tall silent tower guardian in violet-black plate armour, face hidden by a smooth helm with a single violet slit of light. |
| portrait/kain_* | 5505 | Anime visual novel character sprite. Upper body of a slender male mage in his thirties, neat black hair, thin smile, deep blue robe of a scholarly order with silver clasps, holding a closed book. |
| portrait/nexus_* | 6606 | Anime visual novel character sprite. Upper body of an androgynous being in human form, pale skin, white hair, calm cyan glowing eyes, simple grey robe, faint geometric lines on the skin. |
| portrait/oracle_* | 7707 | Anime visual novel character sprite. Upper body of a blind old seeress, long white hair, eyes covered by a pale cloth band, golden robe worn with age, a thin chain with a small sun disc. |

Backgrounds (1280x720, no people, no text), one seed each, picked at generation time and written to
`generated.tsv`:

| Asset | Prompt |
|---|---|
| bg/ashen_capital | Anime dark fantasy game background, ruined gothic capital city covered in grey ash under an eclipsed black sun with a burning corona, broken spires, empty cobblestone plaza, drifting ash, cold blue and ember orange palette, painterly anime background art, no people, no text |
| bg/ashen_forest | Anime dark fantasy game background, forest of dead grey trees and falling ash leaves under an eclipsed sun, narrow dirt road, faint green light between trunks, painterly anime background art, no people, no text |
| bg/sunken_ruins | Anime dark fantasy game background, ancient stone temple half sunk in dark water, broken pillars, pale teal glow under the surface, eclipsed sun in a misty sky, painterly anime background art, no people, no text |
| bg/scar_desert | Anime dark fantasy game background, red desert split by a huge glowing scar in the ground, wind-blown sand, bones of a giant creature, eclipsed sun, painterly anime background art, no people, no text |
| bg/iron_peaks | Anime dark fantasy game background, jagged iron-grey mountains with snow, abandoned mine scaffolds, cold wind, eclipsed sun behind clouds, painterly anime background art, no people, no text |

Free services only: Hugging Face Spaces on the free ZeroGPU quota. The models used so far (Qwen-Image,
Z-Image-Turbo) are Apache-2.0; record the model and seed of every new image in `generated.tsv`.
