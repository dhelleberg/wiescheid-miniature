# Wiescheid • Panoramaflug

Camera 21 is the active camera. Press Space to preview the 48-second move, or use the timeline markers at frames 1, 385, 1009 and 1777. Camera 21 and its lens are keyframed. The animated Zeit und Licht object controls the shared clock, dusk and Christmas lights. Keep Auto cycle enabled and motion at 1× to follow the flight. The optional Wiescheid Remote.py sidebar can still select other cameras.

## 4K rendering

Use Render → Render Animation for 3840 × 2160 at 48 fps in Cycles. The project saves 2,304 numbered 16-bit PNGs under Panoramaflug/frames, alongside the project. Already rendered frames are skipped. Keep those files for recovery. Use an empty output folder after changing the scene or render settings. For a test use Render → Render Image on frames 169, 701, 1511 or 2081.

The separate Render-4K.command in Panoramaflug renders missing frames and encodes the sequence. Use Encode-4K.command after rendering from Blender. Choose only one renderer at a time. Both commands use the saved Blender file and local tools. Keep this folder next to Wiescheid-Panoramaflug.blend. The original web sync remains attached to Wiescheid-Platzrunde.blend.
