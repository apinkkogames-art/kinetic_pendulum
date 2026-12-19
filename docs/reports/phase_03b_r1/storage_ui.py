"""Real editor Save/copy/restart/reopen; delete only the exact two records created here."""
from capture_ui import u,shot,expect
from layout_qa import launch_home
from pathlib import Path
import time,json,tempfile,sqlite3

def own_rows(names):
    # Read-only private database copy, never included in artifacts.
    with tempfile.TemporaryDirectory(prefix='kinetic_03b_owned_read_') as temp:
        folder=Path(temp).resolve();assert folder.is_relative_to(Path(tempfile.gettempdir()).resolve())
        for name in ['creations.db','creations.db-wal']:
            try:(folder/name).write_bytes(u.adb('exec-out','run-as',u.PKG,'cat','databases/'+name))
            except Exception:
                if name=='creations.db':raise
        db=sqlite3.connect('file:'+str(folder/'creations.db')+'?mode=ro',uri=True)
        rows=db.execute('SELECT id,title,compositionJson FROM creations WHERE title IN ('+','.join('?' for _ in names)+')',names).fetchall();db.close()
        return [dict(id=r[0],title=r[1],composition=json.loads(r[2])) for r in rows]

def dialog_closed():
    end=time.monotonic()+20
    while time.monotonic()<end:
        if u.find('Cancel') is None:return
    raise AssertionError('Save did not complete')

def delete_exact(name,owned_id,names):
    current=own_rows(names)
    assert any(r['id']==owned_id and r['title']==name for r in current)
    tree=u.nodes();parents={c:p for p in tree.iter() for c in p}
    title=next(n for n in tree.iter('node') if n.get('text')==name)
    panel=title
    while panel is not None:
        matches=[n for n in panel.iter('node') if n.get('text')=='Delete']
        if matches:break
        panel=parents.get(panel)
    assert panel is not None
    u.tap(matches[0]);expect('Delete this creation?');assert name in ' '.join(u.texts())
    u.click('Delete');time.sleep(.7)
    assert not any(r['id']==owned_id for r in own_rows(names))

def run():
    suffix=str(time.time_ns());names=['03B_UI_'+suffix,'03B_COPY_'+suffix];created=[];result={}
    try:
        assert not own_rows(names)
        launch_home();u.reach('Songs');u.fill('Neon');u.click('Open');u.reach('Use This Song')
        u.click('Edit arrangement');expect('MY VERSION · SCORE STUDIO');u.reach('Add note');shot('ui_storage_note_added')
        u.click('Save');expect('Cancel');u.fill(names[0]);expect('Cancel');u.click('Save');dialog_closed()
        rows=own_rows(names);assert len(rows)==1;first=rows[0];created.append((first['title'],first['id']))
        score=first['composition']['arrangement'];events=[list(map(int,x.split(','))) for x in score.split('|')[8].split(';')]
        assert [0,120,72,88,0] in events
        result['savedEditedEvent']=[0,120,72,88,0]
        # Actual application restart, then native library reopen and audition.
        launch_home();u.click('My creations');u.click(names[0]);u.click('Edit arrangement');expect('MY VERSION · SCORE STUDIO')
        assert own_rows(names)[0]['composition']==first['composition']
        u.click('Audition');time.sleep(.7);expect('Pause');u.click('Pause');shot('ui_storage_reopened_editor')
        u.click('Save');expect('Save as new');u.fill(names[1]);u.click('Save as new');u.click('Save');dialog_closed()
        rows=own_rows(names);assert len(rows)==2
        copy=next(r for r in rows if r['title']==names[1]);created.append((copy['title'],copy['id']))
        assert copy['id']!=first['id'] and copy['composition']==first['composition']
        assert next(r for r in rows if r['id']==first['id'])['composition']==first['composition']
        result.update(savedAppRestartReopen=True,uiSaveAsNewUnique=True,scoreAndSettingsExact=True,
            createdIds=[x[1] for x in created],ownedScoreSha256=__import__('hashlib').sha256(score.encode()).hexdigest(),status='PASS_EXECUTED_UI_STORAGE_OWNER_UAT_PENDING')
    except BaseException as e:result.update(status='FAIL',error=repr(e))
    finally:
        try:
            launch_home();u.click('My creations')
            for name,owned_id in created:delete_exact(name,owned_id,names)
            result['isolatedQaRowsRemoved']=len(created)
            result['noOwnedQaRowsRemain']=not own_rows(names)
        except BaseException as e:result.update(cleanupError=repr(e),status='PARTIAL')
        (u.OUT/'UI_STORAGE_RESULTS.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result),flush=True)
    if result['status'].startswith('FAIL'):raise RuntimeError(result)
if __name__=='__main__':run()
