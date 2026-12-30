from pathlib import Path
folder=Path(__file__).parent.resolve()
for filename in ['lights.py','garden.py','figures.py','court.py','panel.py','render.py']:
 if (folder/filename).exists():exec(compile((folder/filename).read_text(),filename,'exec'))
