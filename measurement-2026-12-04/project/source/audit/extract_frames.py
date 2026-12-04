"""Extract six frames from the pinned set-1 head-camera recording with ffmpeg."""
import argparse
import hashlib
import subprocess
import tempfile
from pathlib import Path
from PIL import Image

SOURCE_SHA256='005885e835ddec88ec683c7ed9d6e4b757341ffb9eda37a629cc9d1193efcc34'
# Offset from set1 episode metadata, followed by the recorded episode-relative indices.
SELECTION = {0:(0,(736,744,949)),5:(3754,(875,901,1202))}

def extract(video, target, ffmpeg):
    assert hashlib.sha256(video.read_bytes()).hexdigest()==SOURCE_SHA256
    target.mkdir(exist_ok=True,parents=True)
    frames=[(ep,idx,base+idx) for ep,(base,idxs) in SELECTION.items() for idx in idxs]
    expr='select='+'+'.join(f'eq(n\\,{total})' for _,_,total in frames)
    with tempfile.TemporaryDirectory() as work:
        subprocess.run([ffmpeg,'-v','error','-i',str(video),'-vf',expr,'-fps_mode','passthrough','-start_number','0',str(Path(work)/'%02d.png')],check=True)
        paths=sorted(Path(work).glob('*.png'))
        assert len(paths)==len(frames)
        for p,(ep,idx,_) in zip(paths,frames):
            im=Image.open(p).convert('RGB')
            # Use a consistent crop across both episodes. Keep table edge and release height.
            w,h=im.size
            im=im.crop((0,round(.19*h),w,round(.94*h)))
            im.save(target/f'e{ep}-f{idx}.jpg',quality=94,subsampling=0)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('head_video',type=Path);p.add_argument('output_dir',type=Path)
    p.add_argument('--ffmpeg',default='ffmpeg')
    args=p.parse_args();extract(args.head_video,args.output_dir,args.ffmpeg)
