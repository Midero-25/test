# In this town, don't say "I'm busy"
Source for a vertical 3D short (1080x1920, 24 fps, about 88 s), rendered with Blender (bpy) Cycles.

Set `WORK` to a folder holding `venv/`, `fonts/` and `models/`, then:

1. `src/vo.py`: voiceover and word timings, from `src/script_lines.py`
2. `src/audio.py`: score, sound effects and mix (needs `fluidsynth` and FluidR3_GM)
3. `render_all.sh`: renders every shot in `src/shots.py`; single-shot draft: `src/render.py 04a preview 3`
4. `src/compose.py out.mp4`: camera moves, grade and captions; mux with `aud/mix.wav`

`src/core.py`, `chars.py` and `sets.py` hold the materials, characters and sets.

## Finished video

`In_This_Town_Im_Busy.mp4` (1080x1920, 24 fps, 88.6 s, with sound).
