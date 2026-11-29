#!/usr/bin/env python3
"""Create a free Edge TTS voiceover and timed SRT captions."""
import argparse, asyncio, sys
from pathlib import Path
VOICES={"english":"en-US-AriaNeural","roman-urdu":"hi-IN-MadhurNeural","roman-hindi":"hi-IN-MadhurNeural"}
def stamp(ms):
    ms=max(0,int(ms)); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"
async def generate(text,voice,audio_path,srt_path,rate):
    import edge_tts
    communicate=edge_tts.Communicate(text,voice,rate=rate); bounds=[]
    audio_path=Path(audio_path); audio_path.parent.mkdir(parents=True,exist_ok=True)
    with audio_path.open('wb') as out:
        async for c in communicate.stream():
            if c['type']=='audio': out.write(c['data'])
            elif c['type']=='WordBoundary': bounds.append((int(c['offset']/10000),int(c['duration']/10000),c['text']))
    if audio_path.stat().st_size<1000: raise RuntimeError("TTS returned no usable audio.")
    entries=[]
    for i in range(0,len(bounds),3):
        g=bounds[i:i+3]; start=g[0][0]; end=max(start+250,g[-1][0]+g[-1][1]); label=' '.join(x[2] for x in g)
        if label.strip(): entries.append((start,end,label))
    srt_path=Path(srt_path); srt_path.parent.mkdir(parents=True,exist_ok=True)
    with srt_path.open('w',encoding='utf-8') as f:
        for n,(s,e,t) in enumerate(entries,1): f.write(f"{n}\n{stamp(s)} --> {stamp(e)}\n{t}\n\n")
    return len(bounds),len(entries)
async def main_async(a):
    text=Path(a.script).read_text(encoding='utf-8').strip()
    if not text: raise RuntimeError("Script is empty.")
    words,caps=await generate(text,a.voice or VOICES[a.language],a.audio,a.captions,a.rate)
    print(f"VOICE_OK words={words} captions={caps}")
def main():
    p=argparse.ArgumentParser(); p.add_argument('--script',required=True); p.add_argument('--audio',default='output/voiceover.mp3'); p.add_argument('--captions',default='output/captions.srt'); p.add_argument('--language',choices=VOICES,default='english'); p.add_argument('--voice'); p.add_argument('--rate',default='+0%')
    a=p.parse_args()
    try: asyncio.run(main_async(a))
    except Exception as e: print(f"ERROR: {e}",file=sys.stderr); sys.exit(1)
if __name__=='__main__': main()
