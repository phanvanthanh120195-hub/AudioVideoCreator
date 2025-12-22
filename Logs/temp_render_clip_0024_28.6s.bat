@echo off
ffmpeg -y -hide_banner -loglevel error -loop 1 -t 28.623 -i images/63.jpg -stream_loop -1 -t 28.623 -i overlays/13.mp4 -filter_complex_script Logs\temp_filter_clip_0024_28.6s.txt -map [video] -r 24 -t 28.623 -c:v libx264 -preset veryfast -b:v 1500k -maxrate 1500k -bufsize 3000k -pix_fmt yuv420p "clip_storage\clip_0024_28.6s.mp4"
