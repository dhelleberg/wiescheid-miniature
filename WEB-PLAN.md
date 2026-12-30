# Wiescheid in Blender and Three.js

Proposal for a local preview and a separately published interactive site.

## What changes where

Blender owns the landscape, landmark models, placements, camera bookmarks, motion and lighting intent. Three.js owns interaction, streaming, rendering quality and the on-screen remote. Generated web assets are disposable. Changes to a roof, a flight path or a camera go into Blender once. A browser visitor can change time, speed or viewpoint locally without modifying the model.

Initially point the exporter at [Wiescheid-Platzrunde.blend](Wiescheid-Platzrunde.blend). Keep that path in one local configuration file so the project can advance to a new edition deliberately. A backup or an older study saved later must never become the web source by accident.

## Daily workflow

1. Open the Blender master and run the local TypeScript, Vite and Three.js viewer alongside it. The viewer loads the last successful export immediately.
2. Save in Blender. An external watcher waits for a complete save and queues a background Blender process. Coalesce repeated saves and discard stale results. A separate **Preview unsaved edits** action could later export a temporary snapshot. This keeps heavy work out of the live Blender session.
3. In a staging directory, the exporter reads evaluated objects and generates a manifest, static geometry, textures, animation tracks and control data. Use persistent IDs stored as Blender custom properties. Detect duplicate IDs on copies and missing IDs on new objects. Assign IDs in the authoring file, never only in a temporary export.
4. Start with a complete rebuild for correctness. Use content hashes to reuse identical browser assets. Once tested, cache export work per dependency group. A changed texture affects all its material users, and moving a building between tiles invalidates both tiles. Unknown dependencies trigger a full rebuild.
5. Check references, bounds, coordinates, animation and file sizes. After validation, atomically replace the local manifest and notify the viewer through a [Vite custom event](https://vite.dev/guide/api-hmr.html). Fetch changed files first, swap together on a frame boundary and release unused GPU resources. Keep the current view, clock and remote settings. A failed build leaves the last working preview visible with a helpful error.
6. Website code changes follow the normal Vite development workflow. A public release is a separate, deliberate step. Publish the exact tested asset set with the viewer to static hosting, upload the manifest last and retain the prior release for rollback. Visitors need only the site files. Keep Blender, MCP, source data and development services private.

## What crosses the boundary

The current scene has 20 cameras, 1,080 light objects and 1,152 frames at 24 fps. Its landscape meshes alone account for approximately 8.76 million triangles before modifiers. The packed aerial texture measures 9,000 × 12,100. Preserve the editable full-resolution scene and derive smaller representations during export.

| Asset | Export and browser behaviour |
| --- | --- |
| Scene manifest | Versioned schema with stable IDs, asset hashes, bounds, dependencies, quality levels, camera and control records. Use metres throughout. Convert Blender XYZ to web X, Z, −Y once, including quaternion and camera basis conversions. Check against known landmarks. |
| Village | Load a low-detail board first. Stream higher-detail ground, roads and houses by location and camera distance. Lock shared tile boundaries. Keep Haus Graven and the Weihnachtshaus separately replaceable. Prefetch along the glider and train paths. |
| Models and textures | Use GLB with reusable materials. Bake unsupported procedural surfaces to texture maps. Tile the aerial image, generate mipmaps and use KTX2 where supported. Compare close-ups against Blender before choosing compression. [Three.js GLTFLoader](https://threejs.org/docs/pages/GLTFLoader.html) supports compressed geometry, textures and instancing with the relevant decoders configured. |
| Trees and repeat objects | Export nursery prototypes and placement, scale and yaw per instance. Use [InstancedMesh](https://threejs.org/docs/pages/InstancedMesh.html) per spatial tile and material. Keep distant vegetation simple. |
| Motion | In an isolated export process, evaluate the timeline with speed controls at 1. Sample transforms as positions and quaternions, with one consistent hierarchy. Export separate glider, car and rail tracks, plus wheel spin and direction-dependent lamps. Check frame 1153 against frame 1. Preserve continuous rotation and explicitly handle route resets. Interpolate by elapsed time independently of display refresh rate. |
| Cameras | Export static poses, projection, framing and focus. For camera 07, export its world-space offset and fixed orientation relative to the glider's position. Banking the glider should leave the horizon stable. Apply the same rule to the existing train and car tracking constraints. |
| Day and night | Sample Blender's automatic dusk curve and each lighting circuit's response to manual darkness. Preserve the independent master and zone levels. Use emissive windows and batched LED points, selective bloom, baked light spill and a small pool of nearby lights. Keep the 32,235 festive bulbs steady once illuminated. |
| Interaction | Orbit and zoom, jump to bookmarks, follow a vehicle, play or scrub the loop, and set Day, Dusk, Night or Auto. Mirror the current remote's independent speed controls. Changes to browser controls are local to the visitor. |

The [Blender glTF manual](https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html) describes custom properties and animation export. Use glTF for the data it represents well. Export evaluated driver results and a separate control description so the web build has no dependency on Blender's Python runtime. A new Blender-only effect may need a new web implementation. Flag unsupported effects during export.

## First working milestone

Build a low-detail village overview with a detailed Turmstraße tile, the Weihnachtshaus and the D-7158 glider. Include free orbit, camera 07, camera 16, a time slider and the glider speed control. Use the existing [daylight flyover](Platzrunde/Turmstrasse.png) as a visual reference.

- At normal speed, compare camera 07 at frames 58 and 77. Verify the street crossing, heading, roll and horizon. Check the transition from frame 1152 to 1.
- Change the circuit on a working copy and save. Verify the local viewer updates the motion while retaining the existing terrain files, current time and viewpoint.
- Change a roof detail and confirm the local model updates. Try a broken export and confirm the previous scene remains usable.
- Compare the Christmas display by day, dusk and night. Verify brightness controls and steady illumination. Check the overview and the close-up on desktop and a representative phone.
- Measure preview latency, download size, peak memory and frame times. Suggested starting targets are under 10 MB for the opening overview and 30 fps on the reference phone. Revise after measurement.

Then add the castle and its camera 07 pass at frame 465, railway, cars, remaining bookmarks, remaining tiles and mobile quality settings. Before public release, carry over the existing data credits, review redistribution rights for imagery and fonts, and test a clean build with no local project files available.
