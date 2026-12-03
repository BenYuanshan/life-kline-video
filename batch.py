import argparse,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--configs',required=True);p.add_argument('--audio');p.add_argument('--out',required=True);p.add_argument('--font');p.add_argument('--hook',default='auto');p.add_argument('--theme',default='paper');p.add_argument('--size',type=int,default=1080);p.add_argument('--fps',type=int,default=30);a=p.parse_args();files=sorted(Path(a.configs).glob('*.json'));assert files,'No JSON configs found';root=Path(a.out);root.mkdir(parents=True,exist_ok=True)
for f in files:
    cmd=[sys.executable,str(Path(__file__).with_name('studio.py')),'--config',str(f),'--out',str(root/(f.stem+'.mp4')),'--previews',str(root/(f.stem+'_previews')),'--hook',a.hook,'--theme',a.theme,'--size',str(a.size),'--fps',str(a.fps)]
    if a.audio:cmd+=['--audio',a.audio]
    if a.font:cmd+=['--font',a.font]
    subprocess.run(cmd,check=True)
