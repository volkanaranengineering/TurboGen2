# joins the frames made by go.mjs (fr/00000.jpg ...) into the video
ffmpeg -v error -y -framerate 30 -i fr/%05d.jpg -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 21 -maxrate 5M -bufsize 10M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart TG200-manufacturing-assembly-r4.1.mp4
