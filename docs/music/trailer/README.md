# The trailer's song

The trailer (`tools/ShotHarness/films/make-trailer.ps1`) has a song of its own under its voiced lines, made on 2026-12-01 with Google's **Lyria 3.5** from `prompt.txt` with the user's own key, by `node tools/ShotHarness/films/lyria.mjs docs/music/trailer/prompt.txt docs/music/trailer [takes]`. It is instrumental, 88 seconds, timed to the trailer's four parts: Twinleaf Town (0 to 16 s), the battle (16 to 31 s), Dialga and Palkia (31 to 53 s) and Spear Pillar, with its biggest moment as Giratina comes (about 71 s).

- `take1.ogg`, `take2.ogg`: both takes, encoded from Lyria's WAV (Vorbis, quality 0.4). **Take 2 is the trailer's**, chosen by the user; `make-trailer.ps1` uses it unless `-Music` names another.
- `take<n>-lyria.txt`: the section marks Lyria sent back.

The takes carry Google's SynthID watermark. A new cut of the trailer that changes its timing changes `prompt.txt` and makes new takes.
