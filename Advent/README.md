# Wiescheid • Haus Graven and the Weihnachtshaus

Open [Wiescheid-Weihnachtshaus.blend](../Wiescheid-Weihnachtshaus.blend) and select Rendered shading. The display is part of the village all year. The lights fade in at dusk, stay steady overnight and fade out at dawn. Auto starts at frame 302 in evening light. Frame 1 is day and 577 is night.

For the optional control panel, open the embedded text `Wiescheid Remote.py` in Blender’s Text Editor and click Run Script once per session. In the 3D Viewport, press N and choose Wiescheid. The **Weihnachtshaus** slider controls the entire display. Expand **Advent lighting** to adjust the roof, garden, snowflakes and courtyard. A value of 1 is the intended brightness. The same properties are available on the control object without the sidebar.

| Camera | View |
| --- | --- |
| 20 | [Beide Orte](Beide-Orte.png) shows Haus Graven at lower left and the Weihnachtshaus at upper right |
| 05 | Haus Graven and the moat |
| 13 | Burghof shows the courtyard of Haus Graven |
| 16 | [Weihnachtshaus](Weihnachtshaus.png) shows both houses from the aerial reference angle |
| 17 | [Lichtergarten](Lichtergarten.png) looks along the fence |
| 18 | [Rentierschlitten](Rentierschlitten.png) frames Santa, the reindeer and the penguins |
| 19 | [Adventshof](Adventshof.png) looks into the courtyard |

The supplied aerial photograph informed the two roof patterns, ridge star, wall motifs, fence and garden arrangement. The garden figures and courtyard details also draw on [WDR's coverage](https://www1.wdr.de/nrw/bergisches-land/kreis-mettmann/weihnachtshaus-leuchtet-langenfeld-100.html). Bulb spacing, figures and the arrangement behind the houses are miniature interpretations. The two original house shells remain hidden in the scene.

## Rebuilding the study

Run `zsh build.sh 16 17 18 19` from this directory on the original Mac with Blender 5.3. The build reads the previous Haus Graven edition, uses geometry helpers in Nord and writes tests/proof.blend plus test renders. Run `zsh verify.sh` to check the light controls, camera count, road samples and train spacing. The release file in the project root is separate from this test build. The script `zsh final.sh` renders the views from cameras 16 to 18 from the release. Camera 19 uses the dusk render from the verified test build.
