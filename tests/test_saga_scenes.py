"""Every scene a saga character can open must point at a dialogue that exists."""
from story import content


def test_every_character_scene_has_a_dialogue():
    dialogues = content.dialogues()
    missing = []
    for cid, prof in content.characters().items():
        for scene in prof.get("scenes", []):
            if scene["id"] not in dialogues:
                missing.append(f"{cid}:{scene['id']}")
    assert not missing, f"scenes without dialogues: {missing}"
