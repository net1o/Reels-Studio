#!/usr/bin/env python3
"""End-to-end local pipeline: script text -> free TTS -> captions -> MP4."""
import argparse, subprocess, sys
from pathlib import Path

def run(cmd):
    print('+',' '.join(map(str,cmd)))
    subprocess.run(list(map(str,cmd)),check=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--script',required=True); p.add_argument('--images',required=True); p.add_argument('--output',default='output/reel-final.mp4')
    p.add_argument('--language',choices=['english','roman-urdu','roman-hindi'],default='english')
    p.add_argument('--voice'); p.add_argument('--rate',default='+0%'); p.add_argument('--music')
    a=p.parse_args(); out=Path(a.output); audio=out.parent/'voiceover.mp3'; captions=out.parent/'captions.srt'
    run([sys.executable,'scripts/create_voice.py','--script',a.script,'--audio',audio,'--captions',captions,'--language',a.language,'--rate',a.rate]+(['--voice',a.voice] if a.voice else []))
    cmd=[sys.executable,'scripts/assemble_reel.py','--audio',audio,'--images',a.images,'--captions',captions,'--output',out]
    if a.music: cmd+=['--music',a.music]
    run(cmd)
if __name__=='__main__': main()
