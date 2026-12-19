"""First-party vector gesture diagrams, drawn specifically for Face Music; no reference assets."""
from pathlib import Path
from html import escape
R=Path('app/src/main/res')
outline='M60,14 C36,14 24,34 26,64 C28,90 44,106 60,108 C76,106 92,90 94,64 C96,34 84,14 60,14 Z'
eyes='M36,52 Q43,47 50,52 M70,52 Q77,47 84,52'
brows='M34,41 Q43,35 52,40 M68,40 Q77,35 86,41'
nose='M60,56 L56,70 L64,70'
def path(data,color='#FCFAFF',width=2.8,fill='@android:color/transparent'):
 return f'    <path android:pathData="{data}" android:strokeColor="{color}" android:strokeWidth="{width}" android:strokeLineCap="round" android:strokeLineJoin="round" android:fillColor="{fill}" />\n'
for name in ['neutral','smile','head','brows','mouth','eyes']:
 s='<?xml version="1.0" encoding="utf-8"?>\n<!-- Original Kinetic Music face instruction illustration, Phase 07. -->\n<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="120dp" android:height="120dp" android:viewportWidth="120" android:viewportHeight="120">\n'
 s+=path(outline,'#8854FF',3.0,'#190E24')
 if name=='head':
  s+=path('M47,50 Q53,46 59,51 M74,50 Q80,46 85,50')
  s+=path('M73,55 L81,69 L70,72 M56,86 Q72,93 83,81')
  s+=path('M5,57 L19,57 M12,49 L4,57 L12,65 M101,57 L115,57 M108,49 L116,57 L108,65','#B779FF',3.3)
 elif name=='eyes':
  s+=path(brows)+path('M35,52 Q43,62 52,52 M68,52 Q77,62 85,52')
  s+=path('M39,57 L36,62 M47,57 L49,62 M73,57 L71,62 M81,57 L84,62','#B779FF',2)
  s+=path(nose)+path('M43,81 Q60,97 77,81','#B779FF',3.3)
 else:
  s+=path(eyes)
  s+=path('M34,32 Q43,25 52,31 M68,31 Q77,25 86,32' if name=='brows' else brows)
  s+=path(nose)
  if name=='smile':s+=path('M39,79 Q60,102 81,79 Q60,86 39,79 Z','#B779FF',2.5,'#8854FF')
  elif name=='mouth':s+=path('M60,78 C45,78 45,100 60,100 C75,100 75,78 60,78 Z','#B779FF',3,'#000000')
  else:s+=path('M44,84 Q60,86 76,84','#B779FF',3)
  if name=='brows':s+=path('M43,24 L43,13 M38,18 L43,12 L48,18 M77,24 L77,13 M72,18 L77,12 L82,18','#19F1FF',2.8)
 s+='</vector>\n';(R/'drawable'/('face_guide_'+name+'.xml')).write_text(s,encoding='utf-8')
values={
'values':[
 ['Relaxed face','Smile','Head left / right','Raise eyebrows','Open mouth','Close both eyes'],
 ['Silent. Look at the camera to calibrate.','Hold a smile to start and sustain the arrangement.','Keep smiling. Harmony changes at the next bar.','Add an upper harmony while music plays.','Increase musical energy and note density.','Hold about 1 second for one fill, then reopen.'],
 'Normal blinking does nothing. Three ordinary blinks are only a test, not a performance gesture.','Detailed guide'],
'values-es':[
 ['Rostro relajado','Sonrisa','Cabeza izquierda / derecha','Levantar cejas','Abrir la boca','Cerrar ambos ojos'],
 ['Silencio. Mira a la cámara para calibrar.','Mantén la sonrisa para iniciar y seguir tocando.','Sigue sonriendo. La armonía cambia al próximo compás.','Añade una armonía aguda mientras suena la música.','Aumenta la energía y la densidad de notas.','Mantén un segundo para un relleno y reabre.'],
 'Un parpadeo normal no hace nada. Tres parpadeos son solo una prueba, no un gesto musical.','Guía detallada'],
'values-de':[
 ['Entspanntes Gesicht','Lächeln','Kopf links / rechts','Brauen heben','Mund öffnen','Beide Augen schließen'],
 ['Still. Zur Kalibrierung in die Kamera schauen.','Lächeln halten, um zu starten und weiterzuspielen.','Weiterlächeln. Harmonie wechselt am nächsten Takt.','Während der Musik eine hohe Harmonie ergänzen.','Mehr Energie und Notendichte.','Etwa eine Sekunde für einen Fill, dann öffnen.'],
 'Normales Blinzeln bewirkt nichts. Dreimal blinzeln ist nur ein Test, keine Spielgeste.','Ausführliche Anleitung'],
'values-fr':[
 ['Visage détendu','Sourire','Tête gauche / droite','Lever les sourcils','Ouvrir la bouche','Fermer les deux yeux'],
 ['Silence. Regardez la caméra pour calibrer.','Gardez le sourire pour lancer et maintenir la musique.','Gardez le sourire. Harmonie à la prochaine mesure.','Ajoutez une harmonie aiguë pendant la musique.','Augmentez énergie et densité de notes.','Une seconde pour un fill, puis rouvrez les yeux.'],
 'Un clignement normal ne fait rien. Trois clignements sont un test, pas un geste musical.','Guide détaillé'],
'values-pt-rBR':[
 ['Rosto relaxado','Sorriso','Cabeça esquerda / direita','Levantar sobrancelhas','Abrir a boca','Fechar os dois olhos'],
 ['Silêncio. Olhe para a câmera para calibrar.','Mantenha o sorriso para iniciar e continuar.','Continue sorrindo. Harmonia no próximo compasso.','Adicione harmonia aguda durante a música.','Aumente energia e densidade de notas.','Segure um segundo para uma virada e reabra.'],
 'Uma piscada normal não faz nada. Três piscadas são só um teste, não um gesto musical.','Guia detalhado'],
'values-ja':[
 ['表情をリラックス','笑顔','頭を左・右へ','眉を上げる','口を開く','両目を閉じる'],
 ['無音。カメラを見て調整します。','笑顔を保つとアレンジが始まり続きます。','笑顔のまま。次の小節で和声が変わります。','演奏中に高音の和声を加えます。','エネルギーと音数を増やします。','約1秒閉じるとフィル1回。その後開けます。'],
 '通常のまばたきでは変化しません。3回のまばたきは確認テストで、演奏操作ではありません。','詳しいガイド'],
'values-ko':[
 ['편안한 표정','미소','머리 왼쪽 / 오른쪽','눈썹 올리기','입 벌리기','두 눈 감기'],
 ['무음. 카메라를 보고 보정하세요.','미소를 유지하면 편곡이 시작되고 계속됩니다.','미소를 유지하세요. 다음 마디에서 화음 변경.','연주 중 높은 화음을 더합니다.','에너지와 음표 밀도를 높입니다.','약 1초 감으면 필 한 번. 이후 다시 뜨세요.'],
 '일반적인 눈 깜박임은 아무 동작도 하지 않습니다. 세 번 깜박이는 것은 확인용 테스트이며 연주 제스처가 아닙니다.','자세한 안내'],
'values-b+zh+Hant':[
 ['放鬆表情','微笑','頭轉左 / 右','抬起眉毛','張開嘴巴','閉上雙眼'],
 ['靜音。看向相機完成校準。','保持微笑即可開始並持續播放編曲。','保持微笑。下一小節切換和聲。','演奏中加入高音和聲。','增加音樂能量與音符密度。','閉眼約一秒觸發一次加花，再睜眼。'],
 '一般眨眼不會觸發效果。眨眼三次只是測試，並非演奏手勢。','詳細指南'],
}
for locale,(titles,captions,note,detail) in values.items():
 s='<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
 if locale!='values':s+='    <!-- UNVERIFIED_TRANSLATION: native proofreading pending. -->\n'
 entries=[('face_guide_title_'+str(i),v) for i,v in enumerate(titles)]+[('face_guide_caption_'+str(i),v) for i,v in enumerate(captions)]+[('face_blink_note',note),('face_detailed_guide',detail)]
 for key,value in entries:s+=f'    <string name="{key}">'+escape(value).replace("'",r"\'")+'</string>\n'
 (R/locale/'strings_face_guide.xml').write_text(s+'</resources>\n',encoding='utf-8')
print('6 original vector diagrams + 8 localized instruction sets')
