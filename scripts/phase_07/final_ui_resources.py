from pathlib import Path
from html import escape
R=Path('app/src/main/res')
rows={'values':['Ready · Smile to play','Preparing camera…'],'values-es':['Listo · Sonríe para tocar','Preparando cámara…'],
 'values-de':['Bereit · Zum Spielen lächeln','Kamera wird vorbereitet…'],'values-fr':['Prêt · Souriez pour jouer','Préparation de la caméra…'],
 'values-pt-rBR':['Pronto · Sorria para tocar','Preparando câmera…'],'values-ja':['準備完了 · 笑顔で再生','カメラを準備中…'],
 'values-ko':['준비 완료 · 미소로 재생','카메라 준비 중…'],'values-b+zh+Hant':['已就緒 · 微笑開始','正在準備相機…']}
for locale,values in rows.items():
 s='<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
 if locale!='values':s+='    <!-- UNVERIFIED_TRANSLATION: native proofreading pending. -->\n'
 for key,value in zip(['face_camera_ready','face_camera_preparing'],values):s+=f'    <string name="{key}">{escape(value)}</string>\n'
 (R/locale/'strings_face_camera_state.xml').write_text(s+'</resources>\n',encoding='utf-8')
p=Path('app/src/main/java/com/kineticmusic/pendulum/ui/FaceMusicScreen.kt')
s=p.read_text(encoding='utf-8')
# Two earlier implementation helpers used the Windows default text codec. Repair only
# demonstrably mojibaked new Face source, preserving approved historical Hand source.
for _ in range(4):
 repaired=[]
 for line in s.splitlines():
  if any(c in line for c in ['Ã','Â','â']):
   try:line=line.encode('cp1252').decode('utf-8')
   except (UnicodeEncodeError,UnicodeDecodeError):pass
  repaired.append(line)
 s='\n'.join(repaired)+'\n'
p.write_text(s,encoding='utf-8')
print('Readiness resources written; Face source UTF-8 checked')
