#!/bin/zsh
set -e
test -f sequence/0216.png
ffmpeg -v error -framerate 24 -start_number 1 -i sequence/%04d.png -frames:v 216 -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -movflags +faststart -metadata title="Wiescheid • Haus Graven" ../Wiescheid-Vorschau.mp4
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=width,height,duration,nb_read_frames,avg_frame_rate ../Wiescheid-Vorschau.mp4
