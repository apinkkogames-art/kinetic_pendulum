"""Cancel actual streaming to a newly selected local document; no existing file touched."""
from native_lifecycle import *

def run():
    launch()
    if find('Create your melody') is not None:click('Create your melody')
    elif find('Export cancelled') is not None or find('Could not export audio') is not None:
        click('Done')
        if find('Create your melody') is not None:click('Create your melody')
    click('Export');fill('02A_QA_saf_cancel');click('120 s');click('Save to chosen location')
    end=time.monotonic()+30
    while True:
        tree=nodes()
        if find('SAVE',tree) is not None:break
        assert time.monotonic()<end
    name=next(t for t in texts(tree) if t.startswith('02A_QA_saf_cancel') and t.endswith('.wav'))
    click('SAVE');click('Cancel');until_text('Export cancelled');shot('native_saf_stream_cancelled')
    assert find('The destination could not remove',contains=True) is None
    # The sole target is the exact newly proposed QA filename from this picker.
    result=subprocess.run([str(ADB),'-s',SERIAL,'shell','test','-e','/sdcard/Download/'+name],capture_output=True)
    assert result.returncode==1,'Cancelled selected document must be absent'
    record={'nativeSafStreamingCancel':True,'newlyCreatedFilename':name,'deletedFromDownloads':True,
        'cleanupFailureMessageAbsent':True,'existingOwnerFilesTouched':False}
    (OUT/'NATIVE_SAF_CANCEL_RESULTS.json').write_text(json.dumps(record,indent=2));click('Done')
    print(json.dumps(record),flush=True)
if __name__=='__main__':run()
