from native_qa import *
from capture_audio import capture
from create_resources import PROGRAMS
def run():
    results=[];state=OUT/'NATIVE_PROGRAM_RESULTS.json'
    if state.exists():results=json.loads(state.read_text())
    if find('Audition selected instrument') is None:
        if find('Composer') is None:
            if find('Home') is not None:click('Home')
            click('Create your melody')
        if find('Play') is not None:click('Play')
        click('Sound');find_click('Instrument')
    shot('instrument_chooser')
    for i,name in enumerate(PROGRAMS):
        if i<len(results):continue
        find_click(name)
        tree=nodes()
        assert any((n.get('selected')=='true' or n.get('checked')=='true') and any(c.get('text')==name for c in n.iter('node')) for n in tree.iter('node')),(name,'selection marker missing')
        # Choice stays open; explicit audition schedules a real short phrase on the worker.
        click('Audition selected instrument')
        time.sleep(.25);shot(f'program_selection_{i+1:02}')
        measurement=capture(f'program_native_{i+1:02}',3)
        assert measurement['rmsDbfs']>-80 and measurement['clippingCount']==0
        results.append({'program':name,'modelIdentity':name.lower().replace(' ','_'),
            'selectionVerified':True,'actualOutput':measurement,'perceivedDistinctness':'OWNER_PENDING'})
        state.write_text(json.dumps(results,indent=2));print(json.dumps({'completedPrograms':i+1,'program':name}),flush=True)
    click('Done');click('Pause');shot('sound_media_level');back()
    if find('Discard changes') is not None:click('Discard changes')
    elif find('Discard') is not None:click('Discard')
    print(json.dumps(preserved()),flush=True)
if __name__=='__main__':run()
