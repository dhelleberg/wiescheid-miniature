t=bpy.data.texts['Wiescheid Remote.py']
code=t.as_string()
keys=['Weihnachtshaus',roof,yard,flakes,court]
code=code.replace("']:o[key]=1.","']:o[key]=1.\n   for key in "+repr(keys)+":\n    if key in o:o[key]=1.")
code=code.replace("'Landmarks']:slider(box,key)","""'Landmarks']:slider(box,key)
  if 'Weihnachtshaus' in o:
   slider(box,'Weihnachtshaus')
   header,details=box.panel('WIESCHEID_ADVENT',default_closed=True)
   header.label(text='Advent lighting')
   if details:
    for key in ['Roof lights','Garden lights','Snowflakes','Courtyard lights']:slider(details,key)""")
code=code.replace('header,details=box.panel','header,details=ui.panel')
assert 'WIESCHEID_ADVENT' in code and 'if key in o' in code
compile(code,'Wiescheid Remote.py','exec')
t.clear();t.write(code);t.use_module=False
t=bpy.data.texts['Wiescheid • START']
old=t.as_string();t.clear()
t.write("""# Turmstraße • Weihnachtshaus

The scene opens on camera 16 in automatic evening light. Use 17 for the pavement,
18 for the sleigh and 19 for the courtyard. Run Wiescheid Remote.py once per
Blender session to display the Wiescheid sidebar. Choose Rendered and Dusk or Night.
The main Weihnachtshaus slider controls the entire installation. Expand Advent lighting
for individual circuits. Day switches the installation off. Auto fades in at dusk,
holds steady through the night and fades out at dawn. The miniatures stay in place.

Source material includes the supplied aerial photograph for the house pair and WDR
photographs for the lights and figures. The courtyard layout and visitors are
interpretations. The LED spacing and number of figures are scaled for the diorama.
https://www1.wdr.de/nrw/bergisches-land/kreis-mettmann/weihnachtshaus-leuchtet-langenfeld-100.html

"""+old.replace('Wiescheid-Haus-Graven.blend','Wiescheid-Weihnachtshaus.blend'))
