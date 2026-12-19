"""Native document picker and 360/393dp export layout matrix. Restore display/locales."""
from native_lifecycle import *
from urllib.parse import quote

def run():
    result={};launch()
    if find('Create your melody') is not None:click('Create your melody')
    elif find('Your music is ready.') is not None:click('Done')
    click('Export');fill('02A_QA_saf');click('15 s')
    click('Save to chosen location');shot('native_document_picker')
    result['pickerTexts']=[t for t in texts() if t in ['Downloads','Files in Downloads','List view','Show roots','New folder','More options','SAVE'] or t.startswith('02A_QA_')]
    back();until_text('Give your melody a file.');shot('native_picker_cancel_return')
    assert find('02A_QA_saf') is not None and find('15 s') is not None
    result['pickerCancelKeepsNameAndDuration']=True
    click('Save to chosen location')
    tree=nodes()
    while find('SAVE',tree) is None and find('Save',tree) is None:
        time.sleep(.3);tree=nodes()
    click('SAVE' if find('SAVE',tree) is not None else 'Save')
    until_text('Your music is ready.',180);shot('native_saf_success')
    names=[t for t in texts() if t.startswith('02A_QA_saf') and t.endswith('.wav')];assert len(names)==1
    filename=names[0]
    # Android DocumentsUI defaults to Downloads on this emulator. Validate actual
    # bytes there; don't pretend the file was exported to the primary Music folder.
    file=OUT/'EVIDENCE_UI_saf_15s.wav';file.write_bytes(adb('exec-out','cat','/sdcard/Download/'+filename))
    result['saf']=analyze(file);result['saf']['actualFilename']=filename
    result['saf']['actualLocation']='Download/ (selected by system DocumentsUI)'
    document='content://com.android.externalstorage.documents/document/'+quote('primary:Download/'+filename,safe='')
    # Constructed equivalent document URI is explicitly labeled, not a captured callback.
    result['saf']['equivalentDocumentUriInferredFromSelectedPath']=document
    result['saf']['callbackUriCaptured']=False
    click('Done');click('Export');fill('02A_QA_Long_name_for_readability_and_IME_01234567890123456789')
    original_font=adb('shell','settings','get','system','font_scale').decode().strip()
    original_locale=adb('shell','cmd','locale','get-app-locales',PACKAGE).decode()
    assert original_locale.strip().endswith('[]'),'Do not overwrite a pre-existing language override'
    matrix=[]
    try:
        adb('shell','wm','size','1080x2400')
        for width,density in [(360,480),(393,440)]:
            adb('shell','wm','density',density)
            for font in ['1.0','1.3']:
                adb('shell','settings','put','system','font_scale',font);time.sleep(.8)
                until_text('Export WAV');shot(f'native_export_layout_{width}_{font.replace(".","_")}')
                tree=nodes();assert find('Save to chosen location',tree) is not None
                assert any(n.get('scrollable')=='true' for n in tree.iter('node'))
                matrix.append({'widthDp':width,'fontScale':font,'scrollable':True,'primaryAndSecondaryVisible':True})
        field=next(n for n in nodes().iter('node') if n.get('class')=='android.widget.EditText')
        x,y,r,b=bounds(field);adb('shell','input','tap',(x+r)//2,(y+b)//2);time.sleep(.8)
        shot('native_export_ime_393_font_1_3')
        assert find('Export WAV') is not None
        result['imePrimaryStillVisible']=True;back()
        adb('shell','cmd','locale','set-app-locales',PACKAGE,'--locales','de-DE');time.sleep(1)
        until_text('WAV exportieren');shot('native_export_german_393_font_1_3')
        assert find('Speicherort auswählen') is not None
        result['germanNativeRepresentative']=True
    finally:
        adb('shell','cmd','locale','set-app-locales',PACKAGE)
        adb('shell','settings','put','system','font_scale',original_font)
        adb('shell','wm','size','reset');adb('shell','wm','density','reset');time.sleep(.7)
    result['layoutMatrix']=matrix;result['displayAndLocaleRestored']=True
    result['preservation']=preserved()
    (OUT/'NATIVE_SAF_LAYOUT_RESULTS.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
if __name__=='__main__':run()
