#!/bin/bash
# Assemble Astral Age pilot: 8 scenes x 8s with slow zoom, 0.75s crossfades,
# original synth-pad score generated with ffmpeg oscillators. ~58.75s vertical.
set -e
cd "$(dirname "$0")"
mkdir -p build
for i in 1 2 3 4 5 6 7 8; do
  ffmpeg -v error -y -loop 1 -framerate 24 -i "frames/scene${i}.png" \
    -vf "zoompan=z='min(zoom+0.00045,1.09)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=192:s=1080x1920:fps=24,format=yuv420p" \
    -frames:v 192 -c:v libx264 -preset veryfast -crf 20 "build/clip${i}.mp4"
done
# crossfade chain: 8 clips, 0.75s fades -> 64 - 7*0.75 = 58.75s
ffmpeg -v error -y \
  -i build/clip1.mp4 -i build/clip2.mp4 -i build/clip3.mp4 -i build/clip4.mp4 \
  -i build/clip5.mp4 -i build/clip6.mp4 -i build/clip7.mp4 -i build/clip8.mp4 \
  -filter_complex "\
[0:v][1:v]xfade=transition=fade:duration=0.75:offset=7.25[x1]; \
[x1][2:v]xfade=transition=fade:duration=0.75:offset=14.5[x2]; \
[x2][3:v]xfade=transition=fade:duration=0.75:offset=21.75[x3]; \
[x3][4:v]xfade=transition=fade:duration=0.75:offset=29[x4]; \
[x4][5:v]xfade=transition=fade:duration=0.75:offset=36.25[x5]; \
[x5][6:v]xfade=transition=fade:duration=0.75:offset=43.5[x6]; \
[x6][7:v]xfade=transition=fade:duration=0.75:offset=50.75,format=yuv420p[v]" \
  -map "[v]" -c:v libx264 -preset veryfast -crf 20 build/video-only.mp4
# synth pad score: A-major-add9 drone (A2 E3 A3 C#4 E4) + slow shimmer, 58.75s
ffmpeg -v error -y -f lavfi -i "sine=frequency=110:sample_rate=44100:duration=58.75" \
  -f lavfi -i "sine=frequency=164.81:sample_rate=44100:duration=58.75" \
  -f lavfi -i "sine=frequency=220:sample_rate=44100:duration=58.75" \
  -f lavfi -i "sine=frequency=277.18:sample_rate=44100:duration=58.75" \
  -f lavfi -i "sine=frequency=329.63:sample_rate=44100:duration=58.75" \
  -f lavfi -i "sine=frequency=880:sample_rate=44100:duration=58.75" \
  -filter_complex "\
[0]volume=0.22,tremolo=f=0.10:d=0.5[a0]; \
[1]volume=0.16,tremolo=f=0.12:d=0.5[a1]; \
[2]volume=0.18,tremolo=f=0.15:d=0.5[a2]; \
[3]volume=0.12,tremolo=f=0.18:d=0.5[a3]; \
[4]volume=0.10,tremolo=f=0.20:d=0.5[a4]; \
[5]volume=0.03,tremolo=f=0.25:d=0.6[a5]; \
[a0][a1][a2][a3][a4][a5]amix=inputs=6:normalize=0,afade=t=in:st=0:d=3,afade=t=out:st=53.75:d=5,lowpass=f=2400,aecho=0.8:0.7:60:0.25,volume=0.9[a]" \
  -map "[a]" -c:a aac -b:a 128k build/audio.m4a
ffmpeg -v error -y -i build/video-only.mp4 -i build/audio.m4a \
  -map 0:v -map 1:a -c:v copy -c:a copy -shortest video.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 video.mp4)
echo "duration: $D"
# keyframes sheet: 8 stills, first at D/16, then every D/8; 248x441 each, tile 4x2
for i in 0 1 2 3 4 5 6 7; do
  T=$(awk -v D="$D" -v i="$i" 'BEGIN{printf "%.3f", D*(2*i+1)/16}')
  ffmpeg -v error -y -ss "$T" -i video.mp4 -frames:v 1 \
    -vf "scale=248:441:force_original_aspect_ratio=decrease,pad=248:441:(ow-iw)/2:(oh-ih)/2:black" "build/still-$i.png"
done
ffmpeg -v error -y -i build/still-%d.png -vf "tile=4x2:padding=4:color=black" -frames:v 1 -q:v 3 keyframes.jpg
ffprobe -v error -show_entries stream=codec_name,width,height -show_entries format=duration,size -of default=nw=1 video.mp4
ls -la video.mp4 keyframes.jpg
identify keyframes.jpg 2>/dev/null || python3 -c "from PIL import Image; im=Image.open('keyframes.jpg'); print('sheet', im.size)"
