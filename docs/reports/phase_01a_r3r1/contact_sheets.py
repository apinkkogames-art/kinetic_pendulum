"""Contact sheets only resize/crop real native captures; never fabricate UI or geometry."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageChops
import json
E=Path(__file__).parent/'evidence'
FONT=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',19)
SMALL=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',15)
def main():
    native=json.loads((E/'NATIVE_CATALOG_RESULTS.json').read_text())
    motion=[]
    for i,n in enumerate(native):
        with Image.open(E/f'config_{i+1:02}.png') as a,Image.open(E/n['nativeFrame']) as b:
            diff=ImageChops.difference(a.convert('RGB').crop((0,435,1080,1200)),b.convert('RGB').crop((0,435,1080,1200)))
            changed=sum(1 for pixel in diff.getdata() if max(pixel)>12)
            assert changed>30,(n['title'],'no visible GL motion delta')
            motion.append({'template':n['title'],'pattern':n['expectedPattern'],'changedGlPixelsAbove12':changed,
                'source':'actual paused config vs playing native frame; UI controls excluded; no FPS claim'})
    (E/'NATIVE_MOTION_PIXEL_COMPARISON.json').write_text(json.dumps(motion,indent=2))
    sheet=Image.new('RGB',(1500,1240),'#000000');d=ImageDraw.Draw(sheet)
    d.text((16,12),'19 ACTUAL NATIVE GL FRAMES · POCO_F5_PRO · crop/resize only',font=FONT,fill='white')
    for i,n in enumerate(native):
        x=(i%5)*300;y=50+(i//5)*290
        with Image.open(E/n['nativeFrame']) as im:
            crop=im.crop((0,435,1080,1200));crop.thumbnail((296,225));sheet.paste(crop,(x+(300-crop.width)//2,y))
        d.text((x+9,y+231),f'{i+1:02} · {n["expectedPattern"]}',font=FONT,fill='#19F1FF')
        d.text((x+9,y+258),n['title'],font=SMALL,fill='white')
    sheet.save(E/'MODES_NATIVE_CONTACT_SHEET.jpg',quality=94)
    files=sorted(E.glob('library_verified_*.png'))
    if files:
        sheet=Image.new('RGB',(1500,2580),'#000000');d=ImageDraw.Draw(sheet)
        d.text((16,10),'19 NATIVE LIBRARY VIEWPORTS · actual UI · resize only',font=FONT,fill='white')
        for i,p in enumerate(files):
            x=(i%5)*300;y=45+(i//5)*630
            with Image.open(p) as im:im.thumbnail((280,600));sheet.paste(im,(x+(300-im.width)//2,y))
            d.text((x+10,y+604),f'{i+1:02} · Library viewport',font=SMALL,fill='#19F1FF')
        sheet.save(E/'TEMPLATES_NATIVE_CONTACT_SHEET.jpg',quality=92)
    print('Contact sheets: actual native pixels, cropped/resized only')
if __name__=='__main__':main()
