import sys
from pathlib import Path
root=Path(__file__).parent
sys.path.insert(0,str(root.parent))
import film
from tempfile import TemporaryDirectory
with TemporaryDirectory(dir=root) as work:
    folder=Path(work)
    film.COUNT=4
    film.WIDTH,film.HEIGHT=768,432
    assert len(film.inspect(folder))==4
    for i,f in enumerate((169,701,1511,2081),1):
        (folder/f'Wiescheid-{i:04d}.png').symlink_to(root/f'proof-20-{f}.png')
    assert not film.inspect(folder)
    film.encode(folder,folder/'test.mp4')
    print('Sequence validation and encode passed')
