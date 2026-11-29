#!/usr/bin/env python3
"""Render vertical social video from audio + images/video + optional SRT captions."""
import argparse, subprocess, sys, shutil, tempfile
from pathlib import Path
W,H,FPS=1080,1920,30
def run(cmd,label):
    p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    if p.returncode: raise RuntimeError(f"{label} failed:\n{p.stderr[-2500:]}")
def duration(path):
    p=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(path)],capture_output=True,text=True)
    if p.returncode: raise RuntimeError(p.stderr)
    return float(p.stdout.strip())
def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--audio',required=True); src=ap.add_mutually_exclusive_group(required=True); src.add_argument('--images'); src.add_argument('--video')
    ap.add_argument('--captions'); ap.add_argument('--music'); ap.add_argument('--music-volume',type=float,default=.12); ap.add_argument('--output',required=True); ap.add_argument('--width',type=int,default=W); ap.add_argument('--height',type=int,default=H); ap.add_argument('--fps',type=int,default=FPS); ap.add_argument('--crf',type=int,default=20)
    a=ap.parse_args(); audio=Path(a.audio); out=Path(a.output)
    for b in ('ffmpeg','ffprobe'):
        if not shutil.which(b): raise RuntimeError(f"{b} not found on PATH")
    if not audio.is_file(): raise RuntimeError(f"Audio missing: {audio}")
    if a.captions and not Path(a.captions).is_file(): raise RuntimeError("Captions missing")
    d=duration(audio); out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='reelstudio_') as tmp:
        td=Path(tmp)
        if a.images:
            ims=sorted(p for p in Path(a.images).iterdir() if p.suffix.lower() in ('.jpg','.jpeg','.png','.webp'))
            if not ims: raise RuntimeError("No images in visuals folder")
            seg=d/len(ims); parts=[]
            for i,im in enumerate(ims):
                part=td/f'seg{i:03}.mp4'; frames=max(1,round(seg*a.fps))
                vf=f"scale={a.width*2}:{a.height*2}:force_original_aspect_ratio=increase,crop={a.width*2}:{a.height*2},zoompan=z='min(zoom+0.08/{frames},1.08)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={a.width}x{a.height}:fps={a.fps},format=yuv420p"
                run(['ffmpeg','-y','-hide_banner','-loglevel','error','-loop','1','-framerate',str(a.fps),'-i',str(im),'-t',str(seg),'-vf',vf,'-an','-c:v','libx264','-preset','veryfast','-crf',str(a.crf),str(part)],'image segment'); parts.append(part)
            manifest=td/'list.txt'; manifest.write_text(''.join(f"file '{p.as_posix()}'\n" for p in parts)); vin=['-f','concat','-safe','0','-i',str(manifest)]
        else:
            if not Path(a.video).is_file(): raise RuntimeError("Video missing")
            vin=['-stream_loop','-1','-i',a.video]
        cmd=['ffmpeg','-y','-hide_banner','-loglevel','error']+vin+['-i',str(audio)]
        if a.music: cmd+=['-stream_loop','-1','-i',a.music]
        vf=f"scale={a.width}:{a.height}:force_original_aspect_ratio=increase,crop={a.width}:{a.height},fps={a.fps},format=yuv420p"
        if a.captions:
            style="FontName=DejaVu Sans,FontSize=62,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=5,Shadow=1,Alignment=2,MarginV=190"
            vf+=f",subtitles='{Path(a.captions).resolve()}':force_style='{style}'"
        cmd+=['-vf',vf,'-map','0:v:0']
        if a.music: cmd+=['-filter_complex',f"[1:a]volume=1[voice];[2:a]volume={max(0,min(1,a.music_volume))}[bg];[voice][bg]amix=inputs=2:duration=first[mix]",'-map','[mix]']
        else: cmd+=['-map','1:a:0']
        cmd+=['-t',str(d),'-c:v','libx264','-preset','veryfast','-crf',str(a.crf),'-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',str(out)]
        run(cmd,'FFmpeg render')
    p=subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height','-show_entries','format=duration,size','-of','json',str(out)],capture_output=True,text=True,check=True)
    import json
    meta=json.loads(p.stdout); streams=meta.get('streams',[]); v=next((x for x in streams if x.get('codec_type')=='video'),None); au=next((x for x in streams if x.get('codec_type')=='audio'),None)
    if not v or not au or (v.get('width'),v.get('height'))!=(a.width,a.height): raise RuntimeError("Output validation failed")
    print(f"RENDER_OK {out} {a.width}x{a.height} {meta['format'].get('duration')}s")
if __name__=='__main__':
    try: main()
    except Exception as e: print(f"ERROR: {e}",file=sys.stderr); sys.exit(1)
