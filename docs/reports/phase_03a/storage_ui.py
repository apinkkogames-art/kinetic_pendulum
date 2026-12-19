"""Save/rename/copy/reopen/delete using only distinctly named new Song UI records."""
from native_ui import *

def card_action(title,action):
    tree=nodes();parents={child:parent for parent in tree.iter() for child in parent}
    n=find(title,tree);assert n is not None,title
    while n is not None:
        texts_in=[x.get('text') for x in n.iter('node')]
        if title in texts_in and action in texts_in:
            tap(find(action,n));return
        n=parents.get(n)
    raise AssertionError(('Card action absent',title,action))
def main():
    result={}
    original='03A_UI_Solar_QA';copy='03A_UI_Solar_Copy_QA';renamed='03A_UI_Solar_Renamed_QA'
    if '--resume' not in sys.argv:
        open_songs();fill('Solar');click('Open');reach('Use This Song')
        click('Save');fill(original);click('Save');time.sleep(.6);shot('ui_song_saved')
        click('Save');fill(copy);click('Save as new');click('Save');time.sleep(.6)
        shot('ui_song_save_as_new');back();back();back()
    else: result['harnessNote']='Resume after capitalized My Creations selector failed; initial Save and Save as New already executed.'
    reach('My creations')
    assert find(copy) is not None and find(original) is not None
    click(copy);assert find('Composer') is not None;click('Play');time.sleep(.8);click('Pause');shot('ui_saved_song_reopened')
    back();card_action(copy,'Rename');fill(renamed);click('Save');time.sleep(.6)
    assert find(renamed) is not None;shot('ui_song_renamed')
    for title in [renamed,original]:
        card_action(title,'Delete')
        tree=nodes();assert find('“'+title+'” will be permanently removed from this device.',tree) is not None
        click('Delete');time.sleep(.5)
    result.update(save=True,saveAsNew=True,reopenPlay=True,rename=True,deleteOnlyNewQaRecords=True,status='PASS_EXECUTED_UI_ASSERTIONS')
    shot('ui_creations_after_qa_cleanup')
    (OUT/'UI_STORAGE_RESULTS.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
if __name__=='__main__':main()
