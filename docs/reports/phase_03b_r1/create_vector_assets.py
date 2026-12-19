"""Original 24-unit glyph family and geometric atmosphere; no downloaded source."""
from pathlib import Path
from PIL import Image,ImageDraw
import math,json
ROOT=Path(__file__).resolve().parents[3]
SRC=ROOT/'design/source/phase_03b_r1';RES=ROOT/'app/src/main/res'
glyphs={
'hand_camera':['M8 12V5a1.5 1.5 0 0 1 3 0v6 M11 10V3a1.5 1.5 0 0 1 3 0v8 M14 11V5a1.5 1.5 0 0 1 3 0v8 M17 12V9a1.5 1.5 0 0 1 3 0v7c0 4-3 6-7 6-3 0-5-1-7-4l-3-5c-1-2 1-3 2-2l3 3'],
'face_camera':['M8 2H3v5 M16 2h5v5 M3 17v5h5 M21 17v5h-5','M18 11c0 5-3 8-6 8s-6-3-6-8V8c0-7 12-7 12 0Z','M9 9h.1 M15 9h.1 M9 14c2 2 4 2 6 0'],
'home':['M3 10 12 3 21 10','M5 9v12h14V9','M10 21v-7h4v7'],
'templates':['M3 3h7v7H3Z M14 3h7v7h-7Z M3 14h7v7H3Z M14 14h7v7h-7Z'],
'creations':['M5 3h11l3 3v15H5Z','M8 10h8 M8 14h6'],
'songs':['M9 17V5l11-2v12','M9 5v4l11-2','M9 17c0 4-6 4-6 1s6-4 6-1 M20 15c0 4-6 4-6 1s6-4 6-1'],
'favorite':['M12 21 3 12C-3 4 7-1 12 6c5-7 15-2 9 6Z'],
'search':['M17 17 22 22','M19 10a9 9 0 1 1-18 0 9 9 0 1 1 18 0'],
'export':['M12 3v12 M7 8l5-5 5 5','M4 14v7h16v-7'],
'audio':['M3 9h4l5-5v16l-5-5H3Z','M16 8c3 2 3 6 0 8 M19 4c6 4 6 12 0 16'],
'visual':['M2 12c5-10 15-10 20 0-5 10-15 10-20 0Z','M15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0'],
'instrument':['M4 3h16v18H4Z','M8 3v11 M12 3v11 M16 3v11 M9 14v7 M15 14v7'],
'palette':['M20 13c4-10-11-15-16-7-5 8 2 16 9 15 4-1-3-7 2-7Z','M7 8h.1 M12 6h.1 M17 9h.1 M6 13h.1'],
'save':['M4 3h13l4 4v14H3V3Z','M7 3v6h9V3 M7 21v-8h10v8'],
'share':['M8 11 17 5 M8 13l9 6','M8 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0 M22 4a3 3 0 1 1-6 0 3 3 0 1 1 6 0 M22 20a3 3 0 1 1-6 0 3 3 0 1 1 6 0'],
'settings':['M4 7h16 M4 17h16','M9 3v8 M15 13v8'],
'privacy':['M12 2 21 6v6c0 5-5 8-9 10-4-2-9-5-9-10V6Z','M8 12l3 3 5-6'],
'terms':['M5 2h10l4 4v16H5Z','M14 2v5h5 M8 11h8 M8 15h8 M8 18h5'],
'about':['M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0','M12 11v6 M12 7h.1'],
'note':['M9 17V5l11 3v5','M9 17c0 5-7 5-7 1s7-5 7-1','M15 18h8 M19 14v8'],
'phrase':['M3 5v14 M21 5v14 M3 5h4 M17 5h4 M3 19h4 M17 19h4','M7 11h4 M13 14h4 M9 8h4'],
'duplicate':['M9 9h12v12H9Z','M15 6V3H3v12h3'],
'undo':['M8 4 3 9l5 5','M3 9h11c9 0 9 12 0 12'],
'redo':['M16 4 21 9l-5 5','M21 9H10C1 9 1 21 10 21'],
'section':['M3 4h18v16H3Z','M9 4v16 M15 4v16'],
'close':['M5 5l14 14 M19 5 5 19'],
'back':['M15 4 7 12l8 8'],
'play':['M7 3v18l15-9Z'],
'pause':['M7 4v16 M17 4v16'],
'reset':['M4 8h5V3','M4 8C8-1 22 4 21 13c0 9-13 12-17 5'],
'language':['M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0','M3 12h18 M12 3c-6 5-6 13 0 18 6-5 6-13 0-18'],
}
(SRC/'icons').mkdir(exist_ok=True);(RES/'drawable').mkdir(exist_ok=True)
for name,paths in glyphs.items():
 svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#FCFAFF" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">'+''.join(f'<path d="{p}"/>' for p in paths)+'</svg>'
 (SRC/'icons'/f'{name}.svg').write_text(svg,encoding='utf-8')
 xml='<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">'+''.join(f'<path android:pathData="{p}" android:fillColor="#00000000" android:strokeColor="#FCFAFF" android:strokeWidth="1.75" android:strokeLineCap="round" android:strokeLineJoin="round"/>' for p in paths)+'</vector>'
 (RES/'drawable'/f'studio_{name}.xml').write_text(xml,encoding='utf-8')
for name in ['songs','composer','settings']:
 im=Image.new('RGB',(2880,1080),'#000000');d=ImageDraw.Draw(im);parts=[]
 def line(points,color,width):
  d.line([(x*3,y*3) for x,y in points],fill=color,width=width*3)
  parts.append('<polyline points="'+' '.join(f'{x:.2f},{y:.2f}' for x,y in points)+f'" fill="none" stroke="{color}" stroke-width="{width}"/>')
 if name=='songs':
  for i in range(55):
   x=490+i*8;h=20+130*(.5+.5*math.sin(i*.18))**2
   line([(x,180-h/2),(x,180+h/2)],'#49213d' if i%5 else '#a7247b',3)
 elif name=='settings':
  for r in range(40,190,22):
   line([(770+r*math.cos(t/100),190+r*math.sin(t/100)) for t in range(-235,80)],'#382a48' if r%3 else '#7f386d',2)
  line([(770,190),(855,135)],'#FF2BB5',3)
 else:
  for i in range(5):
   line([(x,180+45*math.sin(x/75+i*.3)*math.sin(x/250)) for x in range(490,960)],['#44243c','#784166','#FF2BB5','#45376b','#44375d'][i],1)
 (SRC/f'bg_{name}_premium.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="960" height="360" viewBox="0 0 960 360"><rect width="960" height="360" fill="#000000"/>'+''.join(parts)+'</svg>',encoding='utf-8')
 im=im.resize((1440,540),Image.Resampling.LANCZOS)
 im.save(RES/'drawable-nodpi'/f'bg_{name}_premium.webp',quality=87,method=6)
kt='''package com.kineticmusic.pendulum.ui
import androidx.compose.material3.Icon
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.painterResource
import com.kineticmusic.pendulum.R
@Composable internal fun StudioIcon(name: String,color: Color=White,modifier: Modifier=Modifier) {
    val id=when(name) {
'''+''.join(f'        "{n}" -> R.drawable.studio_{n}\n' for n in glyphs)+'''        else -> R.drawable.studio_about
    }
    Icon(painterResource(id),null,modifier,tint=color)
}
'''
(ROOT/'app/src/main/java/com/kineticmusic/pendulum/ui/StudioIcons.kt').write_text(kt,encoding='utf-8')
print(len(glyphs),'original vector icons; three 960x360 atmosphere assets')
