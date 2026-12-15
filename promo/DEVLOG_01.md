# Devlog 1: what the prototype claimed and what it did

[Draft. Edit the voice to your own before posting.]

The first version of Eclipsebound came out of a long session with an AI coding tool. Its documents said
the game had crafting, eight item rarities, levels up to 100 and seven story routes. The code had six
rarities, no crafting, and two of the endings could not be reached at all.

So the work since then has been checking every claim against the game:

- Every main ending now has a test that plays the real choices and checks which ending you get.
- Class descriptions used to promise summoned skeletons, traps and healing. None existed. The
  descriptions now say what the skills do, and the Berserker's "stronger when wounded" became real code.
- Arabic text ran left to right with broken letters; Korean and Japanese showed empty boxes.
- Dialogue scenes outside the capital showed the capital's background, because the code asked for a
  property that did not exist.

What is still missing: painted art for six of the seven characters, real sound, and players.
If you try the build, the most useful thing you can tell me is where you got stuck and how long it took.

[link to the build]
