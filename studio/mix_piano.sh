#!/bin/sh
# usage : mix_piano.sh entree.mp4 sortie.mp4 debut_en_s  (valse de Chopin CC0, voir music/LICENCE.txt)
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1")
ffmpeg -y -loglevel error -i "$1" -ss "$3" -t "$d" -i "$(dirname "$0")/music/chopin-valse-la-mineur.mp3" -map 0:v -map 1:a -c:v copy \
  -af "afade=t=in:d=0.15,afade=t=out:st=$(echo "$d - 0.8" | bc):d=0.8,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 44100 -c:a aac -b:a 192k -shortest "$2"
