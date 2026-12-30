"""Generate seam-padded local colour tiles from the packed Blender orthophoto."""
from pathlib import Path
from PIL import Image
import sys
Image.MAX_IMAGE_PIXELS=150_000_000
folder=Path(sys.argv[1])
with Image.open(folder/'aerial.jpg') as im:
    assert im.size==(9000,12100)
    for row in range(11):
        for col in range(9):
            x,y=col*1000,row*1100
            im.crop((x-4,y-4,x+1004,y+1104)).save(folder/f'land-{col}-{row}.jpg',quality=96,subsampling=0)
    im.thumbnail((4096,4096), Image.Resampling.LANCZOS)
    im.save(folder/'terrain.jpg',quality=90)
