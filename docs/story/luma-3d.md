# Rejected character prototype — not active

Scott rejected this procedural model on October 29 for poor visual quality and placement. The game no longer loads its renderer or CSS. Illustrated Luma is restored; prototype files are retained only as development references. The notes below describe the rejected experiment, not current game behavior.

# Real-time Luma

Luma now has an original geometric 3D character in the live game, rendered with a pinned local Three.js runtime. This replaces her static atlas portrait only after her GLB loads. Other mentors retain their existing art. The model is a stylized interpretation of the existing fairy, with lavender hair, a petal dress, violet eyes, and turquoise wings.

Movement includes hovering, wingbeats, blinks, head turns, and a greeting gesture. `MouthOpen` morph weights follow precomputed audio-energy cues against the exact cached MP3's `currentTime`. This is speech-synchronized mouth opening/closing rather than phoneme-specific lip shapes. Replaying, pausing, muting, ending, changing scenes, and hiding the page keep the mouth synchronized or closed. Motion off keeps a static 3D pose. No new voice API calls or credential access are needed.

## Files

- Model/source: `hub/static/assets/models/luma.glb`, `assets/blender/luma.blend`, `assets/blender/build_luma.py`.
- Playback: `hub/static/luma3d.js` and `luma3d.css`.
- Cues: `hub/build_luma_cues.py`, `hub/static/audio/openai/luma-cues.json`.
- Dependency provenance/licenses: `hub/static/vendor/three/`.

## Checks

`node hub/test_luma3d.mjs` loads the actual GLB/morph geometry with real Three.js and checks control mapping, audio timing, blink, pose reset, motion preferences, hidden/disposed lifecycle, and unavailable-WebGL fallback. `python3 hub/build_luma_cues.py --self-test` and `--check` verify signal processing and all71 clips.

Live Wand Hall checks confirmed a nonzero actual mouth morph while the OpenAI welcome MP3 played, zero morph after muting, and unchanged render frame count while Motion was off. Voice and motion were restored afterward. Main campaign checksum stayed unchanged. No story advancement or sensor events were needed for the check.
