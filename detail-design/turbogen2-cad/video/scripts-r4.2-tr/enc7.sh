# joins pictures, the deep voice and the subtitles; kept under 100 MB each so that GitHub accepts the files
one(){ cd /home/user/$1; ffmpeg -y -v error -framerate 30 -i fr/%05d.jpg -i voice2.wav -i tr2.srt -map 0:v -map 1:a -map 2:s -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 22 -maxrate 3300k -bufsize 8M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 160k -ac 2 -c:s mov_text -metadata:s:a:0 language=tur -metadata:s:s:0 language=tur -disposition:s:0 0 -movflags +faststart $2.mp4; }
one $1 $2
