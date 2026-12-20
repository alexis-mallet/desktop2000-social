#!/bin/bash
# usage: var.sh src outprefix boxY boxH "ligne1" "ligne2"
set -e
S="$1"; O="$2"; BY=$3; BH=$4; L1="$5"; L2="$6"
F=/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf
ENC="-c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -an -movflags +faststart"
# A cadre : vidéo à 82 % sur fond flou
ffmpeg -v error -y -i "$S" -filter_complex "[0:v]split[a][b];[a]scale=270:480,boxblur=12,scale=1080:1920,eq=brightness=-0.12[bg];[b]scale=886:1574[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2" $ENC "${O}_A-cadre.mp4"
# B recadrée : zoom 110 %, +4 % de vitesse, couleurs un peu plus vives
ffmpeg -v error -y -i "$S" -vf "crop=iw/1.06:ih/1.06,scale=1080:1920,eq=saturation=1.12:contrast=1.04,setpts=PTS/1.04" -r 30 $ENC "${O}_B-recadree.mp4"
# C nouveau hook : nouveau texte posé sur l'ancien pendant 3 s
ffmpeg -v error -y -i "$S" -vf "drawbox=x=60:y=$BY:w=960:h=$BH:color=white@1:t=fill:enable='lt(t,3)',drawtext=fontfile=$F:text='$L1':fontsize=64:fontcolor=black:x=(w-text_w)/2:y=$BY+($BH/2)-72:enable='lt(t,3)',drawtext=fontfile=$F:text='$L2':fontsize=64:fontcolor=0xE4572E:x=(w-text_w)/2:y=$BY+($BH/2)+8:enable='lt(t,3)'" $ENC "${O}_C-nouveau-hook.mp4"
