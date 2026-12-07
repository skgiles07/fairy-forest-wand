# Luma image-to-3D replacement

Scott requested a faithful image-based replacement after rejecting the procedural puppet. `reference-apose.png` was derived with built-in image generation from the original top-left Luma in `hub/static/assets/characters-atlas.png`. It preserves the recognizable face, lavender hair, flower crown, gold-trimmed petal dress, wings, and slippers, in a front-facing A-pose with empty hands.

Current status: reference prepared locally; NOT uploaded, no model generation submitted. Automatic approval review required explicit permission to send this user-derived artwork to Higgsfield/Tripo. Asked Scott to approve that upload plus 19.5 existing Higgsfield credits for one Tripo H3.1 textured GLB. This quote covers mesh generation only, not subsequent rigging. Live game continues to use the illustrated original and new OpenAI voice.

Proposed generation settings, from connected model catalog: model `tripo_h3_1_image_to_3d`, one result, face_limit60000, texture/pbr true, texture/geometry quality detailed, quadtrue, texture_alignment original_image. Tripo ignores text prompts on image-to-3D; likeness must be in the reference. Inspect completed mesh before any live replacement or rigging.

Body auto-rigging is separate from facial animation. A generated mesh may require retopology, inner-mouth geometry, and facial shape keys before convincing phoneme-specific lip sync. Existing offline audio cues and player can be reused, but must not be represented as a finished facial rig.
