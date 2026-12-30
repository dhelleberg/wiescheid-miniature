# Wiescheid im Spätsommer

Open [Wiescheid-Platzrunde.blend](Wiescheid-Platzrunde.blend) in Blender 5.3 for the animated village. The [Three.js viewer](web/README.md) follows saves to this file. The [panorama flight](Panoramaflug/README.md) and [film project](Film/README.md) have separate Blender files.

See [Publishing over SFTP](web/README.md#publishing-over-sftp) to configure automatic deployment from GitHub Actions.

The model covers 1,800 × 2,420 m of Langenfeld-Wiescheid, from the sports ground and hotel to Haus Graven and the glider airfield. One Blender unit equals one metre. North is +Y. The origin is E 359500, N 5666200, 80 m NHN in ETRS89 / UTM zone 32N (EPSG:25832) and DHHN2016. The board spans E 358420–360220 and N 5665380–5667800.

## Sources and interpretation

### Survey and aerial imagery

[Geobasis NRW · Bezirksregierung Köln](https://www.opengeodata.nrw.de/produkte/geobasis/) supplies the following datasets under [Datenlizenz Deutschland – Zero 2.0](https://www.govdata.de/dl-de/zero-2-0).

| Dataset | Use in the miniature |
| --- | --- |
| [DGM1 · 2020](https://www.opengeodata.nrw.de/produkte/geobasis/hm/dgm1_tiff/dgm1_tiff/) | Ground elevation on a 1 m grid, locally adjusted for roads, tracks and the moat |
| [nDOM50 · 2025](https://www.opengeodata.nrw.de/produkte/geobasis/hm/ndom50_tiff/ndom50_tiff/) | Heights above ground on a 0.5 m grid, combined with aerial colours to estimate tree positions and heights |
| [LoD2 · CityGML](https://www.opengeodata.nrw.de/produkte/geobasis/3dg/lod2_gml/lod2_gml/) | Building footprints, wall surfaces and roof shapes, simplified for the model |
| [Digital orthophotos · DOP RGB](https://www.wms.nrw.de/geobasis/wms_nw_dop?service=WMS&request=GetCapabilities) | Recoloured ground texture, vegetation and landmark placement. The original area uses 20 cm per pixel and the south and east extensions use 40 cm per pixel. |

The terrain, height and building files cover nine 1 km tiles, with eastings 358, 359 and 360 each paired with northings 5665, 5666 and 5667. The orthophotos came from WMS layer `nw_dop_rgb`. The [extension download script](Suedost/fetch.py) records the bounding boxes and sample sizes.

### Satellite imagery and map data

- **Contains modified Copernicus Sentinel data (2025).** The [Sentinel-2A Level-2A scene of 11 August 2025](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_32ULB_20250811_1_L2A) informed the colours of fields and pastures in the original village area. The scene ID in Element 84 Earth Search is `S2A_32ULB_20250811_1_L2A`. See the [Copernicus terms](https://dataspace.copernicus.eu/terms-and-conditions).
- **© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)** under the [Open Database Licence 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The local extracts supply roads including [Turmstraße](https://www.openstreetmap.org/way/32441574), railway tracks, fields, fences, hedges, the moat and airfield features including [runway 07/25](https://www.openstreetmap.org/way/100657072). The original extract came through Overpass API and the southern and eastern additions through OpenStreetMap API 0.6.

Local inputs and intermediate files are in [workshop/data](workshop/data/), [Nord/data](Nord/data/) and [Suedost/data](Suedost/data/). The viewer uses exported geometry, textures and animation tracks from Blender.

### Local and photographic references

| Place | References and details |
| --- | --- |
| Wasserburg Haus Graven | [Stadt Langenfeld](https://www.langenfeld.de/Seiten/Bildungszentrum-Klimaschutz-Umwelt-Anfahrt.html) for the site, [LVR · KuLaDig](https://www.kuladig.de/Objektansicht/KLD-245810) and [European Castles Institute · EBIDAT](https://www.ms-visucom.de/cgi-bin/ebidat.pl?id=4245) for the architecture, [neanderland · Burgcafé](https://www.neanderland.de/gastro/burgcafe-wasserburg-haus-graven) for the courtyard café |
| Gravenberg | [Lohmann’s Romantik Hotel Gravenberg](https://www.gravenberg.de/) for the hotel and terrace, [GSV Langenfeld-Wiescheid](https://www.gsv-langenfeld.de/anfahrt-zum-vereinsgelaende-am-gravenberg/) for the sports ground |
| Weihnachtshaus | A supplied aerial photograph for the two roof patterns, star, façade lights, fence and garden layout. [WDR photographs](https://www1.wdr.de/nrw/bergisches-land/kreis-mettmann/weihnachtshaus-leuchtet-langenfeld-100.html) for the illuminated figures and courtyard. Further reading in [Rheinische Post](https://rp-online.de/nrw/staedte/langenfeld/langenfeld-weihnachtshaus-in-wiescheid-leuchtet-wieder_aid-80146257). |

The miniature combines surveys from different years with an imagined late-summer afternoon. Façade details, planting, people, vehicles, lighting and the year-round Christmas display are artistic interpretations. Train, car and glider movements follow choreographed loops. The photographs listed above served as modelling references and are not distributed with the viewer.
