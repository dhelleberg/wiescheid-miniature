# Rebuilding the miniature

The finished file in the parent folder opens independently. These scripts generate a working copy in this folder on the original Mac with Blender 5.3 and the system fonts Georgia and Gill Sans.

Run from the workshop directory.

```sh
../.venv/bin/python prepare.py
zsh launch.sh
zsh shot.sh 01 Wiescheid 3200 2240 16
```

The Python step reads the local data, including the original open map extract and the two state survey tiles. It generates the albedo and a binary geometry cache. The Blender step turns that cache into the model, geometry node instances, display base, lights and cameras. The third step renders a still. Choose camera 02 for Turmstraße, 03 for the train or 04 for the close-up. The review folder contains early proofs and process logs.
