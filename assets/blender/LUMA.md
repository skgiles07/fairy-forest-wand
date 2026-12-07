# Luma — animated 3D fairy

Original stylized character built locally with Blender MCP on October 29, 2026. Lavender hair, violet eyes, pointed ears, flower crown, layered lilac/periwinkle petal dress, turquoise butterfly wings, and a Heartlight necklace follow the existing Luma portrait's visual direction. This is a new geometric interpretation, not an exact reconstruction of the illustration or the reference video.

- `build_luma.py`: procedural editable scene builder. Creates a separate scene, preserving existing scene objects; writes only this character's project outputs.
- `luma.blend`: editable Blender source, including studio camera and lights.
- `luma-preview.png`: transparent studio preview.
- `../../hub/static/assets/models/luma.glb`: single-scene browser asset with embedded materials, no external textures, cameras or lights. Approximately 2.3 MB and 106,000 triangles.

The character faces Blender -Y (glTF +Z), with Blender Z/glTF Y up. `Body`, `Head`, `ArmL`, `ArmR`, `WingL`, and `WingR` are separately parented motion controls. Rebuilds may append Blender numeric suffixes; runtime strips these for control lookup. Facial meshes include `MouthOpen` and `Blink` morph targets, initialized at zero. Shapes are controlled by the browser rather than an exported animation timeline.

`luma3d.js` applies gentle hovering, wingbeats, head motion, a greeting gesture, and blinks. Mouth opening follows precomputed audio energy from the actual cached MP3 and its playback clock. This aligns speech activity and pauses; it does not identify phonemes or produce specific F/V, M/B/P or rounded-vowel visemes. No additional speech-generation requests are required.

The original portrait remains the fallback until the character loads. Other characters retain their illustrations. Motion-off/reduced-motion behavior and paused/muted/ended playback are tested by the frontend lifecycle suite. The source blend preserves a neutral resting face; automatic `.blend1` backups stay local.
