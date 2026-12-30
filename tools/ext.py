import sys,os,glob;sys.path.insert(0,'tools')
from iso import Disc
d=Disc("Jikkyou Powerful Pro Yakyuu '95 (Japan) (Rev 1).bin");os.makedirs('work/f',exist_ok=True)
for n,l,sz,a,b in d.walk():
    if not n.endswith('.STR') : open('work/f/'+n.split('/')[-1],'wb').write(d.readfile(l,sz))
open('work/f/sys.bin','wb').write(d.read(16,8))
