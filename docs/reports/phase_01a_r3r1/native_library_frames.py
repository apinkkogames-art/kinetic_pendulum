from native_qa import *
from create_resources import PRESETS
def run():
    click('Home');click('Templates')
    done=[]
    for i,title in enumerate(PRESETS):
        for attempt in range(20):
            n=find(title)
            if n is not None:
                x,y,r,b=bounds(n)
                if b-y>18:
                    shot(f'library_verified_{i+1:02}');done.append(title);print(title,flush=True);break
            scroll()
        else:raise AssertionError(title)
    (OUT/'NATIVE_LIBRARY_FRAMES.json').write_text(json.dumps(done,indent=2))
if __name__=='__main__':run()
