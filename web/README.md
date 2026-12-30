# Wiescheid · Three.js preview

[Open the local viewer](http://127.0.0.1:5196/) while the preview server is running. The Blender master is [Wiescheid-Platzrunde.blend](../Wiescheid-Platzrunde.blend). This viewer runs on the same Mac as the project. It needs no Blender plug-in, MCP connection or website account.

## Data sources

Select **Sources** at the bottom right or click the Wiescheid logo to see the [full dataset and reference list](../README.md#sources-and-interpretation) in the viewer. The credits are included in the static build.

- [Geobasis NRW](https://www.opengeodata.nrw.de/produkte/geobasis/) provides DGM1 terrain, nDOM50 surface heights, LoD2 buildings and DOP RGB aerial imagery under [DL-DE Zero 2.0](https://www.govdata.de/dl-de/zero-2-0).
- Roads, rail, field boundaries, fences, the moat and airfield features © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
- Contains modified Copernicus Sentinel data (2025). [Sentinel-2A imagery](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_32ULB_20250811_1_L2A) informed the field and pasture colours.
- [Local and photographic references](../README.md#local-and-photographic-references) cover Haus Graven, the hotel, sports ground and Weihnachtshaus.

## Using the preview

1. Start the server with `npm run dev` from this folder, or double-click [Wiescheid.command](Wiescheid.command) in Finder. Leave its terminal open. Stop with Control-C.
2. Open the link. Drag to orbit, right-drag to pan and scroll to zoom. The house icon or R resets the selected view. The camera button lists all 20 viewpoints.
3. Press Play or Space. At normal speed the track lasts 48 seconds. Frame 58 looks down at Turmstraße. Camera 07 follows the sailplane, 08 follows the train and 09 follows a car. Use the sun menu to set Day, Dusk, Night or Auto. Select camera 16 and Night to see the Christmas lights. Auto follows Blender's day and night curve.
4. Save the Blender master with Command-S. The status changes to Exporting, then Blender synced. The last good scene stays visible until a new export is ready. Camera choice, orbit, playhead and lighting selection stay local to the browser. The browser never writes to the model.

The server watches exactly one file. After Save As, restart the server with `WIESCHEID_BLEND="../new-file.blend" npm run dev` to follow that edition. Saving other files or editing an unsaved viewport does not trigger a refresh. If a build fails, check the terminal, correct the model and save again.

## Panorama flight

[Start the flight](http://127.0.0.1:5196/?tour) or open the camera menu and choose **Panorama flight**. The camera follows the regional train, circles the Weihnachtshaus at dusk, crosses the village to Haus Graven and joins the glider on its way to the airfield. Controls fade during playback. Move the pointer or tap to reveal them.

Use Space to pause or continue, the timeline to seek, and R to restart. Orbiting pauses the flight. Auto follows the tour’s own sunset and sunrise. You can override the light with the sun menu. The camera stops at 48 seconds. Press Play to replay or pick a normal camera to restore the previous clock, lighting, speed and playback state.

[src/tour.ts](src/tour.ts) defines the path in web coordinates. The train and glider follow the live Blender tracks on one retimed scene clock. The house and castle use fixed world anchors. The independent glider speed control is disabled during the flight.

For a fresh, silent recording after Blender edits, start the dev server, wait for the sync indicator and run `node tools/record.mjs` from web with Chrome and FFmpeg installed. The recorder writes .work/flight/tour.mp4 at 1920 × 1080 and 48 fps with five shutter samples per frame. Use `--preview` for one JPEG per second. The recording uses the development server and stops if the scene revision changes.

## Render controls

Open Settings on the right of the playback bar. Ultra is the default at desktop widths. Narrow windows start in Balanced. Browsers without floating-point render targets start in Fast.

| Profile | Shadow map | Paused view | Nearby detail |
| --- | --- | --- | --- |
| Ultra | 4096 | 32 exposures, soft sun shadows and two planar reflections at Haus Graven | Up to 280 detailed trees and full terrain tiles |
| Balanced | 2048 | 8 exposures | Up to 80 detailed trees and a smaller terrain radius |
| Fast | 1024 | Single pass | Simplified tree crowns and 4 m terrain |

Ultra and Balanced use HDR with a gentle highlight roll-off, bloom and depth-based contact shading. During playback the viewer approximates depth of field in one pass. Pause to integrate different lens positions and subpixel offsets. The orbit target is in focus. Reduce **Miniature blur** to zero for a sharper background.

**Save 4K still** pauses playback, waits for local scenery, renders 64 Ultra exposures on supported hardware and downloads a PNG without the controls. The original framing fits inside 3840 × 2160 or the portrait equivalent. Use a 16∶9 window for exact UHD. Escape cancels the render. Large captures need additional GPU memory.

Sample PNGs show [Platzrunde](Platzrunde-4K.png), [Haus Graven](Haus-Graven-4K.png) and the [Weihnachtshaus](Weihnachtshaus-4K.png).

## Publishing over SFTP

The [Publish Wiescheid workflow](../.github/workflows/publish-web.yml) runs on the repository’s default branch when a push changes `web/`, `Wiescheid-Platzrunde.blend`, `.gitattributes` or the deployment files. For a manual release, choose **Actions → Publish Wiescheid → Run workflow** on the default branch.

Under **Settings → Secrets and variables → Actions**, create these four **repository secrets** before the first deployment.

| Secret | Value |
| --- | --- |
| `SFTP_HOST` | Server hostname without a URL scheme or path. The workflow uses port 22. |
| `SFTP_USERNAME` | SFTP login with write access to the site directory |
| `SFTP_PASSWORD` | Password for that login |
| `SFTP_PATH` | Target directory as seen by SFTP, such as `public_html/wiescheid` relative to the login directory or `/www/wiescheid` from the SFTP root |

**Optional server verification.** The four secrets above are sufficient. If `SFTP_HOST_KEY` is missing or empty, the workflow warns and continues without verifying the server’s identity. An impostor could receive the SFTP password and files.

To enable verification, set the **repository variable** `SFTP_HOST_KEY` under **Variables** to the public SSH host key verified with your provider. Use the OpenSSH algorithm and full base64 key, such as `ssh-ed25519 AAAA…`, without the hostname. A malformed or mismatched key stops deployment before the password is sent.

The build checks out the Blender master via Git LFS, runs the tests, exports the scene with Blender 5.3.1 and builds the static site. A separate job uploads the **contents** of `web/dist/` directly to the target directory. It creates missing folders, reuses complete hashed scene files and writes the manifest and `index.html` last. Use a dedicated directory because matching files are overwritten. Old assets and unrelated files stay on the server.

The site works at the domain root or a subdirectory such as `/wiescheid/`. Allow the web server to serve `.glb`, `.bin`, `.jpg` and `.json` files. For updates, configure `index.html` and `scene/manifest.json` to revalidate on each visit.

## Implementation

- [tools/dev.mjs](tools/dev.mjs) monitors the file identity, size and modification time to catch Blender's atomic saves. A quiet period coalesces repeated events. One background worker runs at a time. Vite pushes a local status event with polling as a backup.
- [tools/export.py](tools/export.py) runs in an isolated background Blender process with auto-execution disabled. It reads the saved scene, exports indexed GLBs with a custom paint attribute, exports the coarse terrain and calls [tools/terrain.py](tools/terrain.py) for seam-padded aerial tiles paired with metre-spaced elevation samples. It samples 1,153 poses per track including the loop boundary. Nothing is written to the Blender file.
- [tools/sync.mjs](tools/sync.mjs) checks the asset hashes and references, then atomically replaces the scene manifest. It discards stale work if another save arrived. Full Blender extraction runs on each save. The browser reuses unchanged content and loads nearby detail tiles on demand.
- [src/world.ts](src/world.ts) loads models, tree instances, lights, cameras and tracks. Coordinates are in metres, with Blender XYZ mapped to web X, Z, −Y. Browser shaders approximate procedural materials, night illumination and shadows. Decorative LED points and traffic motion are derived from the model. The settings sliders are browser controls.
- [src/surfaces.ts](src/surfaces.ts) uses surface tags for tile, brick, wood, glass, metal and water. A grid selects up to eight nearby fixed lamps per cell. Vehicle and window lights use emissive materials. The lighting is approximate and does not ray-trace shadows from each local lamp.
- [src/lens.ts](src/lens.ts) handles HDR, ambient occlusion, lens sampling, bloom and output colour. [src/moat.ts](src/moat.ts) renders the two water reflections near the castle.
- [src/main.ts](src/main.ts) handles the camera, playback, remote, resizing, sync and interaction. The preview starts paused in daylight to show the glider.

## Scope and checks

This is a local prototype. The exporter expects the model's existing object names, terrain layout, linked data and 24 fps timeline. It handles ordinary mesh edits, existing animation tracks and camera changes. New animation systems, arbitrary Geometry Nodes, material graphs and new light rigs may need explicit exporter support. Only the existing trees use custom instance extraction. Distant scenery uses a 4 m terrain grid, a reduced aerial image and simplified tree crowns. Close views use the original 1 m grid, 20 cm aerial imagery and instances of the 42 Blender tree and shrub models. Browser lighting is an approximation of Cycles.

The local preview transfers about 73 MB of core assets plus nearby tiles. The full scene totals about 256 MB before transport compression. A production release still needs a smaller initial load, mobile device profiling and cache management. No upload is part of development or build.

Tested on macOS with Blender 5.3, Node 26 and Chrome. Use `npm ci` after a fresh checkout. Set `BLENDER` to the Blender executable if installed elsewhere. The full terrain export uses Pillow in `../.venv/bin/python`. On Linux this environment is required. On macOS without the virtual environment, the exporter uses `sips` for the terrain overview and skips fine tiles.

| Command from web/ | Purpose |
| --- | --- |
| `npm run dev` | Start the local watcher and preview on loopback port 5196 |
| `npm run export` | Run a one-off export with the server stopped |
| `npm test` | Validate the manifest checks |
| `node tools/smoke.mjs` | Check desktop and mobile layouts and playback with the development server running |
| `node tools/quality.mjs check` | Measure Chrome animation callbacks at 1360 × 840, test a PNG download and capture settled views with the server running |
| `node tools/gallery.mjs` | Inspect additional views in .work/check-*.png with the server running |
| `node tools/roundtrip.mjs` | Test real Blender saves on a disposable copy using Chrome and port 5197 |
| `npm run build` | Type-check and create a static snapshot in dist from the latest successful local export |

The generated .work folder holds local cache files. The development server keeps older assets so tabs with the previous revision can finish their requests. With the server stopped, .work can be regenerated from the master. Only dist is intended for serving as a static snapshot.
