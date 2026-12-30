# Wiescheid • Gravenberg

Wiescheid-Gravenberg.blend is the expanded, independent edition. All textures, fonts and animation paths are included. In Solid view the foliage uses low-polygon stand-ins. Rendered view or F12 shows the full tree meshes, reflections, depth of field and working lights.

## The southern extension

The file opens on camera 12 at frame 1004 with the regional train passing the football ground. Camera 10 shows Lohmann’s Romantik Hotel Gravenberg at Elberfelder Straße 45. Camera 11 looks over Sportplatz Wiescheid at number 43. The six floodlight masts and hotel terrace follow the Landmarks control. The pitch stays lit at night. Camera 01 frames the entire walnut display. The four coaches follow the eastern track independently for the full bend. The 48-second model railway loop compresses journey times.

Hotel architecture combines surveyed LoD2 masses with illustrative half-timbering, dormers, skylights, terrace furniture and planting. The small match, vehicles and lighting are staged. Reference sites include https://www.gravenberg.de/ and https://www.gsv-langenfeld.de/anfahrt-zum-vereinsgelaende-am-gravenberg/.

## Operating the layout

The animation lasts 48 seconds at 24 fps. Press Space in the 3D viewport to play or pause. Frame 1 is daytime, 289 is dusk, 577 is night, and 865 is dawn. The original four camera markers were replaced with direct camera selection so a shot can play continuously. Cameras 07 to 09 track a glider, the regional train and a car.

The optional Wiescheid panel is active in the current Blender session. After restarting Blender, open Scripting, choose the embedded text Wiescheid Remote.py and press Alt P with the pointer in the Text Editor. Return to Layout and open the sidebar with N. No add-on installation or change to Blender security preferences is needed. The script registers session-only buttons. To make a still, choose a camera, set a time preset, then press F12.

Without the panel the motion and lighting work automatically. Select 00 | WIESCHEID • Control in the Regie collection and use Object Properties → Custom Properties. Turn Auto cycle off to use Night manually from 0 to 1. Dusk reports the computed darkness. Windows, Streets, Vehicles and Landmarks change the four light levels. Cars, Train and Gliders set time multipliers. Changing a multiplier repositions the models relative to frame 1. Zero holds their starting positions. Pause playback to freeze at the current position. Reset returns the controls and time to their defaults.

## Geography and interpretation

The 1,800 × 2,420 m board covers E 358420–360220 and N 5665380–5667800 in ETRS89 / UTM 32N. One unit is one metre. North is +Y and the coordinate origin is E 359500, N 5666200, 80 m NHN. The moated castle adjacent to the airfield is [Wasserburg Haus Graven](https://www.langenfeld.de/Seiten/Bildungszentrum-Klimaschutz-Umwelt-Anfahrt.html). The grass runway follows [07/25](https://www.openstreetmap.org/way/100657072).

[Geobasis NRW](https://www.opengeodata.nrw.de/produkte/geobasis/) provided DGM1 elevation, 2025 nDOM50 surface heights, LoD2 building surfaces and the digital orthophotos. The nine tile IDs are 358, 359 and 360 crossed with 5665, 5666 and 5667. [DL-DE Zero 2.0](https://www.govdata.de/dl-de/zero-2-0). Contains modified Copernicus Sentinel data (2025) in the southern terrain. Roads, tracks, moat and airfield details © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The source extracts are in Suedost/data, Nord/data and workshop/data.

The 4,018 building records include outbuildings. Façades, planting, window patterns, lamp distribution, vehicles, aircraft, runway markings and lighting levels are artistic interpretations of a model railway. The cars follow eight fixed lane paths with no traffic logic. The train shuttles along the visible line and reverses its signals. Gliders fly two looping circuits. Motion is choreographed and represents no timetable or actual flight operations.
