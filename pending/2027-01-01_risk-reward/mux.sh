#!/bin/sh
# Uso: sh mux.sh voce.mp3   (mp3 ElevenLabs della generazione ecJf45DTenDLKbpCJEfr)
# Crea queue/2027-01-01_risk-reward.mp4: il prossimo run lo pubblica.
cd "$(dirname "$0")"
mkdir -p ../../queue
ffmpeg -y -i video_senza_voce.mp4 -i "$1" -filter_complex \
 "[1:a]loudnorm=I=-14:TP=-1.5,adelay=0|0[v];[0:a]volume=-14dB[m];[m][v]amix=inputs=2:duration=first:normalize=0[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k ../../queue/2027-01-01_risk-reward.mp4
