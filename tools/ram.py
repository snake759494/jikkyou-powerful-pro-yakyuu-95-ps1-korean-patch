import sys,os;sys.path.insert(0,'tools')
def ram(st):
    d=open('work/s/%s.st'%st,'rb').read();import re
    i=d.find(b'MainRAM');
    j=d.find(b'MAINRAM') if i<0 else i
    return d,j
