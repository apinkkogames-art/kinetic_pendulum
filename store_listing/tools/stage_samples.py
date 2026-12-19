"""Create only clearly named sample compositions in the existing isolated DEMO QA app."""
from capture import adb, focus, E
from preserve_data import snapshot
import time, json

def tap(x,y):
    focus(); adb('shell','input','tap',x,y);time.sleep(.35)
def save(name):
    tap(600,1150)
    adb('shell','input','keycombination','113','29')
    adb('shell','input','text',name.replace(' ','%s'))
    adb('shell','input','keyevent','4');time.sleep(.3)
    tap(610,1610);time.sleep(.6)
names=['Violet Echo','Cyan Reverie','Midnight Orbit']
for i,name in enumerate(names):
    if i:
        focus();adb('shell','input','keyevent','4');time.sleep(.4)
        tap(610,935);tap(985,208)
    save(name)
(E/'qa_rows_staged.json').write_text(json.dumps(snapshot(),indent=2))
focus();adb('shell','input','keyevent','4');time.sleep(.5)
tap(1000,2495)
print('Created 3 named samples in isolated DEMO QA, no owner rows overwritten.')
