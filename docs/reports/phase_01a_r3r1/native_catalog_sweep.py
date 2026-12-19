from native_qa import *
from capture_audio import capture
from create_resources import PRESETS,PATTERNS
MAPPINGS=['Pendulum','Flower','Wave','Orbit','Half Disc','Disc','Bounding','Spiral','Roundabout','Tunnel','Star','Heart','Infinity','Spoke','Fan','Aurora Ribbon','Lissajous Loom','Tidal Interference','Helix Bloom']
def run():
    results=[]
    # Resume from a named completed result only after checking native current state.
    state=OUT/'NATIVE_CATALOG_RESULTS.json'
    if state.exists():results=json.loads(state.read_text())
    if find('Composer') is not None:
        back()
        if find('Discard changes') is not None:click('Discard changes')
        elif find('Discard') is not None:click('Discard')
    if find('Home') is not None:
        click('Home');click('Templates')
    for i,title in enumerate(PRESETS):
        if i<len(results):continue
        find_click(title);click('Visual')
        assert find(MAPPINGS[i]) is not None,(title,'wrong default animation',texts())
        shot(f'config_{i+1:02}')
        click('Play');time.sleep(.8);shot(f'mode_{i+1:02}')
        if i in [0,1,2,3]:
            print(json.dumps({'stage':'audio','template':title}),flush=True)
            capture(f'native_{i+1:02}',6)
        if i in [0,1,2,3,15,16,17,18]:
            click('Expand canvas');record(f'motion_{i+1:02}',4);shot(f'expanded_{i+1:02}');click('Show controls')
        back()
        if find('Discard changes') is not None:click('Discard changes')
        elif find('Discard') is not None:click('Discard')
        shot(f'template_card_{i+1:02}')
        results.append({'index':i+1,'title':title,'expectedPattern':MAPPINGS[i],'actualSelectionVerified':True,
            'nativeFrame':f'mode_{i+1:02}.png','motion':f'motion_{i+1:02}.mp4' if i in [0,1,2,3,15,16,17,18] else None,
            'audibleByOwner':'PENDING'})
        state.write_text(json.dumps(results,indent=2));print(json.dumps({'completed':i+1,'template':title}),flush=True)
    print(json.dumps(preserved()),flush=True)
if __name__=='__main__':run()
