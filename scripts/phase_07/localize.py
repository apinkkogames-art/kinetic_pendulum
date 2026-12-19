"""Complete draft Face resource translations. Native language proofreading remains pending."""
from pathlib import Path
import xml.etree.ElementTree as ET
import html
R=Path('app/src/main/res')
locales=['values-es','values-de','values-fr','values-pt-rBR','values-ja','values-ko','values-b+zh+Hant']
rows={
'face_guide_short':[
'Rostro relajado = silencio · Sonrisa = tocar\nCabeza = armonía · Cejas = registro alto · Boca = energía\nCierra ambos ojos a propósito = un relleno',
'Entspanntes Gesicht = Stille · Lächeln = Spielen\nKopf = Harmonie · Brauen = Höhen · Mund = Energie\nBeide Augen bewusst schließen = ein Fill',
'Visage détendu = silence · Sourire = jouer\nTête = harmonie · Sourcils = aigus · Bouche = énergie\nFermer volontairement les deux yeux = un fill',
'Rosto relaxado = silêncio · Sorriso = tocar\nCabeça = harmonia · Sobrancelhas = agudos · Boca = energia\nFechar os dois olhos de propósito = uma virada',
'リラックスした表情＝無音 · 笑顔＝再生\n頭＝和声 · 眉＝高音 · 口＝エネルギー\n両目を意図的に閉じる＝フィルを1回',
'편안한 표정 = 무음 · 미소 = 재생\n머리 = 화음 · 눈썹 = 고음 · 입 = 에너지\n두 눈을 의도적으로 감기 = 필 한 번',
'放鬆表情＝靜音 · 微笑＝播放\n轉頭＝和聲 · 抬眉＝高音 · 張嘴＝能量\n刻意閉上雙眼＝一次加花'],
'face_howto':[
'Relaja el rostro y mira a la cámara para calibrar. Una sonrisa deliberada inicia el arreglo completo; mantenla para seguir tocando. Gira la cabeza a izquierda, centro o derecha para cambiar la armonía en el siguiente compás. Levanta las cejas para añadir una armonía aguda y abre la boca para aumentar energía y densidad musical. Un parpadeo normal no hace nada. Cierra ambos ojos durante un segundo para un relleno y vuelve a abrirlos antes de otro. Un rostro neutro relajado desvanece la música. DETENER pausa hasta que te relajes de nuevo. Puedes desactivar gestos en un preset propio y activar un relleno con el botón.',
'Entspanne dein Gesicht und schaue zur Kalibrierung in die Kamera. Ein bewusstes Lächeln startet das ganze Arrangement. Halte es, um weiterzuspielen. Drehe den Kopf nach links, zur Mitte oder rechts: Die Harmonie wechselt am nächsten Takt. Hebe die Brauen für eine hohe Harmonie; öffne den Mund für mehr Energie und Notendichte. Normales Blinzeln bewirkt nichts. Schließe beide Augen etwa eine Sekunde für einen Fill und öffne sie vor dem nächsten erneut. Ein entspanntes neutrales Gesicht blendet die Musik aus. STOPP pausiert, bis du dich wieder entspannst. Gesten lassen sich in eigenen Presets deaktivieren; Fills sind auch per Taste möglich.',
'Détendez le visage et regardez la caméra pour le calibrage. Un sourire volontaire lance tout l’arrangement ; gardez-le pour continuer. Tournez la tête à gauche, au centre ou à droite pour changer l’harmonie à la prochaine mesure. Levez les sourcils pour une harmonie aiguë ; ouvrez la bouche pour enrichir l’énergie et la densité des notes. Un clignement normal ne fait rien. Fermez les deux yeux une seconde pour un fill, puis rouvrez-les avant le suivant. Un visage neutre détendu atténue la musique jusqu’au silence. ARRÊTER met en pause jusqu’au retour à une expression détendue. Les gestes peuvent être désactivés dans un preset personnel ; un bouton permet aussi de déclencher un fill.',
'Relaxe o rosto e olhe para a câmera para calibrar. Um sorriso intencional inicia o arranjo completo; mantenha-o para continuar. Vire a cabeça à esquerda, ao centro ou à direita para mudar a harmonia no próximo compasso. Levante as sobrancelhas para uma harmonia aguda; abra a boca para mais energia e densidade de notas. Uma piscada normal não faz nada. Feche os dois olhos por cerca de um segundo para uma virada e reabra antes da próxima. O rosto neutro relaxado reduz a música até o silêncio. PARAR pausa até você relaxar novamente. Desative gestos em um preset pessoal se preferir; a virada também pode ser acionada pelo botão.',
'カメラを見て表情をリラックスさせ、調整してください。意図的な笑顔でアレンジ全体が始まり、笑顔を保つと演奏が続きます。頭を左・正面・右に向けると、次の小節で和声が変わります。眉を上げると高音の和声が加わり、口を開くとエネルギーと音数が増えます。通常のまばたきでは変化しません。両目を約1秒閉じるとフィルが1回入り、次の操作前には目を開けてください。リラックスした無表情に戻ると音楽がフェードして無音になります。停止後は一度表情をリラックスさせてください。カスタムプリセットで各操作を無効にできます。フィルは画面のボタンでも操作できます。',
'카메라를 보고 편안한 표정을 유지하여 보정하세요. 의도적인 미소로 전체 편곡이 시작되며 미소를 유지하면 연주가 계속됩니다. 머리를 왼쪽, 정면, 오른쪽으로 돌리면 다음 마디에서 화음이 바뀝니다. 눈썹을 올리면 높은 화음이 더해지고 입을 벌리면 에너지와 음표 밀도가 높아집니다. 평소의 눈 깜박임은 아무 동작도 하지 않습니다. 두 눈을 약 1초 감으면 필이 한 번 실행됩니다. 다음 동작 전에는 눈을 다시 뜨세요. 편안한 중립 표정으로 돌아오면 음악이 서서히 무음이 됩니다. 정지 후에는 표정을 먼저 편안하게 해주세요. 맞춤 프리셋에서 제스처를 끌 수 있고 화면 버튼으로도 필을 실행할 수 있습니다.',
'放鬆表情並看向相機完成校準。刻意微笑會開始播放完整編曲，保持微笑即可繼續演奏。將頭轉向左、正中或右，和聲會在下一小節切換。抬眉會加入高音和聲，張嘴則會增加能量與音符密度。一般眨眼不會觸發任何效果。刻意閉上雙眼約一秒可觸發一次加花，再次操作前請先睜眼。回到自然放鬆的表情後，音樂會淡出至靜音。按下停止後，須先放鬆表情才能重新開始。可在自訂預設中停用各項手勢，也可使用畫面按鈕觸發加花。'],
'face_privacy':[
'La cámara y sus mediciones se procesan en este dispositivo. Sin micrófono, reconocimiento de identidad, predicción de emociones ni subidas. El vídeo contiene tu rostro solo cuando pulsas Grabar. Los controles no se guardan como perfil biométrico.',
'Kamerabilder und Messungen bleiben auf diesem Gerät. Kein Mikrofon, keine Identitätserkennung, Emotionsvorhersage oder Uploads. Erst nach Aufnahme enthält das gespeicherte Video dein Gesicht. Die Steuerwerte werden nicht als biometrisches Profil gespeichert.',
'Les images et mesures restent sur cet appareil. Aucun microphone, identification, prédiction d’émotions ou envoi. La vidéo enregistrée contient votre visage seulement si vous appuyez sur Enregistrer. Les commandes ne sont pas stockées comme profil biométrique.',
'A câmera e as medições são processadas neste aparelho. Sem microfone, identificação, previsão de emoções ou envio. O vídeo salvo contém seu rosto apenas quando você toca em Gravar. Os controles não são salvos como perfil biométrico.',
'カメラ画像と測定値は端末内で処理されます。マイク、個人識別、感情予測、アップロードはありません。録画ボタンを押した場合のみ、保存動画に顔が含まれます。操作値を生体認証プロフィールとして保存しません。',
'카메라 영상과 측정값은 기기 안에서 처리됩니다. 마이크, 신원 식별, 감정 예측, 업로드는 사용하지 않습니다. 녹화 버튼을 누른 경우에만 저장 영상에 얼굴이 포함됩니다. 제어값을 생체 인식 프로필로 저장하지 않습니다.',
'相機影像及測量值均在本機處理。無麥克風、身分辨識、情緒預測或上傳。只有按下錄影後，儲存影片才會包含你的臉部。控制值不會儲存為生物辨識設定檔。'],
'face_permission':[
'Face Music usa la cámara solo al pulsar Iniciar cámara. Permite el acceso o abre los ajustes de la app si está bloqueado. No se necesita micrófono.',
'Face Music nutzt die Kamera erst nach Kamera starten. Erlaube den Zugriff oder öffne bei einer Sperre die App-Einstellungen. Kein Mikrofon erforderlich.',
'Face Music utilise la caméra uniquement après Démarrer la caméra. Autorisez son accès ou ouvrez les paramètres de l’application si elle est bloquée. Aucun microphone requis.',
'Face Music usa a câmera somente após Iniciar câmera. Permita o acesso ou abra as configurações do app se estiver bloqueado. Não precisa de microfone.',
'カメラを開始を選んだ後にのみカメラを使用します。アクセスを許可してください。ブロックされた場合はアプリの設定を開いてください。マイクは不要です。',
'카메라 시작을 선택한 뒤에만 카메라를 사용합니다. 접근을 허용하거나 차단된 경우 앱 설정을 여세요. 마이크는 필요하지 않습니다.',
'只有選擇啟動相機後才會使用相機。請允許存取；若遭封鎖，請開啟應用程式設定。不需要麥克風。'],
'face_start_pending':['Mantén la sonrisa…','Lächeln halten…','Gardez votre sourire…','Mantenha o sorriso…','笑顔を保ってください…','미소를 유지하세요…','請保持微笑…'],
'face_lost':['Rostro no disponible · Silencio','Gesicht nicht verfügbar · Still','Visage indisponible · Silence','Rosto indisponível · Silêncio','顔を検出できません · 無音','얼굴 감지 불가 · 무음','無法偵測臉部 · 靜音'],
'face_stopped':['DETENIDO · Relaja el rostro antes de sonreír','GESTOPPT · Vor dem Lächeln Gesicht entspannen','ARRÊTÉ · Détendez le visage avant de sourire','PARADO · Relaxe antes de sorrir novamente','停止中 · 表情をリラックスさせてから笑顔に','정지됨 · 표정을 편안하게 한 뒤 미소 지으세요','已停止 · 請先放鬆表情再微笑'],
'face_model_failed':['No se pudo cargar el modelo facial. Vuelve e inténtalo de nuevo.','Gesichtsmodell konnte nicht geladen werden. Zurückgehen und erneut versuchen.','Impossible de charger le modèle de visage. Revenez et réessayez.','Não foi possível carregar o modelo facial. Volte e tente novamente.','顔モデルを読み込めませんでした。戻って再試行してください。','얼굴 모델을 불러오지 못했습니다. 돌아가서 다시 시도하세요.','無法載入臉部模型。請返回並重試。'],
'face_no_music':['No se grabó ninguna interpretación musical. El vídeo silencioso no se guardó.','Keine musikalische Darbietung aufgenommen. Das stumme Video wurde nicht gespeichert.','Aucune interprétation musicale enregistrée. La vidéo silencieuse n’a pas été sauvegardée.','Nenhuma apresentação musical gravada. O vídeo silencioso não foi salvo.','音楽の演奏が記録されていません。無音の動画は保存されませんでした。','음악 연주가 녹음되지 않았습니다. 무음 영상은 저장되지 않았습니다.','未錄到音樂演奏。無聲影片未儲存。'],
'face_custom_error':['No se pudo leer o guardar el preset. Los datos anteriores se conservaron.','Eigenes Preset konnte nicht gelesen oder gespeichert werden. Vorhandene Daten bleiben erhalten.','Impossible de lire ou d’enregistrer le preset. Les données existantes ont été conservées.','Não foi possível ler ou salvar o preset. Os dados anteriores foram mantidos.','プリセットを読み込みまたは保存できませんでした。既存データは保持されています。','프리셋을 읽거나 저장하지 못했습니다. 기존 데이터는 유지됩니다.','無法讀取或儲存預設。現有資料已保留。'],
'face_custom_empty':['Guarda tu primera copia desde Personalizar preset.','Speichere deine erste Kopie unter Preset anpassen.','Créez votre première copie avec Personnaliser le preset.','Salve sua primeira cópia em Personalizar preset.','プリセットをカスタマイズから最初のコピーを保存してください。','프리셋 맞춤 설정에서 첫 사본을 저장하세요.','請從自訂預設儲存第一份副本。'],
'face_wav_saved':['WAV guardado','WAV gespeichert','WAV enregistré','WAV salvo','WAVを保存しました','WAV 저장됨','已儲存 WAV'],
'face_save_copy':['Guardar una copia','Kopie speichern','Enregistrer une copie','Salvar uma cópia','コピーを保存','사본 저장','儲存副本'],
'face_tempo':['Tempo (BPM)','Tempo (BPM)','Tempo (BPM)','Andamento (BPM)','テンポ（BPM）','템포 (BPM)','速度（BPM）'],
'face_key':['Desplazamiento tonal (semitonos)','Tonhöhenversatz (Halbtöne)','Décalage de tonalité (demi-tons)','Transposição (semitons)','調の移調（半音）','조옮김 (반음)','移調（半音）'],
'face_low':['Grave','Tief','Grave','Grave','低音','낮음','低音'],
'face_normal':['Normal','Normal','Normal','Normal','標準','보통','一般'],
'face_high':['Agudo','Hoch','Aigu','Agudo','高音','높음','高音'],
'face_max_energy':['Energía máxima','Maximale Energie','Énergie maximale','Energia máxima','最大エネルギー','최대 에너지','最高能量'],
'face_variation':['Intensidad de variación','Variationsstärke','Intensité de variation','Intensidade da variação','変化の強さ','변화 강도','變化強度'],
'face_easy':['Fácil','Einfach','Facile','Fácil','簡単','쉬움','容易'],
'face_standard':['Estándar','Standard','Standard','Padrão','標準','표준','標準'],
'face_precise':['Preciso','Präzise','Précis','Preciso','精密','정밀','精確'],
'face_head':['Armonía con cabeza','Kopf-Harmonie','Harmonie par la tête','Harmonia pela cabeça','頭で和声を変更','머리로 화음 변경','轉頭切換和聲'],
'face_brows':['Cejas para agudos','Brauen-Höhen','Sourcils pour les aigus','Agudos pelas sobrancelhas','眉で高音を追加','눈썹으로 고음 추가','抬眉加入高音'],
'face_mouth':['Energía con boca','Mund-Energie','Énergie par la bouche','Energia pela boca','口でエネルギーを調節','입으로 에너지 조절','張嘴調整能量'],
'face_eyes':['Cierre deliberado de ojos','Bewusstes Augenschließen','Fermeture volontaire des yeux','Fechar os olhos de propósito','意図的に両目を閉じる','두 눈 의도적으로 감기','刻意閉上雙眼'],
'face_update_custom':['Actualizar mi copia','Meine Kopie aktualisieren','Mettre à jour ma copie','Atualizar minha cópia','マイコピーを更新','내 사본 업데이트','更新我的副本'],
'face_delete_custom':['¿Eliminar solo este preset propio? Se conservan los arreglos de fábrica.','Nur dieses eigene Preset löschen? Werk-Arrangements bleiben erhalten.','Supprimer uniquement ce preset personnel ? Les arrangements d’origine sont conservés.','Excluir somente este preset pessoal? Os arranjos de fábrica serão mantidos.','このカスタムプリセットのみ削除しますか？標準アレンジは保持されます。','이 맞춤 프리셋만 삭제할까요? 기본 편곡은 유지됩니다.','只刪除此自訂預設嗎？原廠編曲將保留。'],
'face_delete_recording':['¿Eliminar solo esta grabación seleccionada? No se puede deshacer.','Nur diese ausgewählte Aufnahme löschen? Dies lässt sich nicht rückgängig machen.','Supprimer uniquement cet enregistrement sélectionné ? Cette action est irréversible.','Excluir somente esta gravação selecionada? Esta ação não pode ser desfeita.','選択した録画のみ削除しますか？元に戻せません。','선택한 녹화만 삭제할까요? 되돌릴 수 없습니다.','只刪除此選取的錄影嗎？此操作無法復原。'],
}
themes=[
['Arpegios flotantes y respuestas cálidas','Schwebende Arpeggien und warme Antworten','Arpèges aériens et réponses chaleureuses','Arpejos flutuantes e respostas calorosas','浮遊するアルペジオと温かい応答','떠다니는 아르페지오와 따뜻한 응답','漂浮琶音與溫暖應答'],
['Ritmo de baile de cuatro pulsos y transición','Vierer-Tanzpuls mit Fill und Drop','Rythme dansant à quatre temps et transition','Dança em quatro pulsos com virada','4つ打ちのダンスビートとフィル','4박자 댄스 그루브와 필','四拍舞曲節奏與加花'],
['Motivo saltarín y estribillo brillante','Hüpfendes Motiv und heller Refrain','Motif rebondissant et refrain lumineux','Motivo saltitante e refrão brilhante','弾むフックと明るいコーラス','통통 튀는 훅과 밝은 후렴','跳躍主題與明亮副歌'],
['Piano descendente y silencios','Fallende Klavierphrasen und Freiraum','Phrases de piano descendantes et espace','Frases descendentes de piano e espaço','下降するピアノと静かな間','하강하는 피아노 선율과 여백','下行鋼琴樂句與留白'],
['Bajo sincopado y riff a contratiempo','Synkopierter Bass und Offbeat-Riff','Basse syncopée et riff à contretemps','Baixo sincopado e riff no contratempo','シンコペーションのベースと裏拍リフ','당김음 베이스와 엇박 리프','切分低音與反拍樂句'],
['Ostinato ascendente y resolución dramática','Steigendes Ostinato und dramatische Auflösung','Ostinato ascendant et résolution dramatique','Ostinato crescente e resolução dramática','上昇するオスティナートと劇的な解放','상승하는 오스티나토와 극적인 해소','上升頑固音型與戲劇性釋放'],
['Contratiempos suaves y fragmentos cálidos','Sanfte Offbeats und milde Fragmente','Contretemps doux et fragments feutrés','Contratempos suaves e fragmentos tranquilos','柔らかな裏拍と穏やかな断片','부드러운 엇박과 편안한 단편','柔和反拍與溫潤片段'],
['Semicorcheas rápidas y pausas retro','Schnelle Sechzehntel und Arcade-Pausen','Doubles croches rapides et pauses rétro','Semicolcheias rápidas e pausas retrô','速い16分音符とアーケードの休符','빠른 16분음표와 아케이드 쉼표','快速十六分音符與街機停頓'],
['Vaivén de tres tiempos y respuesta suspendida','Dreiertakt und schwebende Antwort','Balancement à trois temps et réponse suspendue','Balanço em três tempos e resposta suspensa','3拍子の揺れと余韻のある応答','3박자의 흔들림과 여운 있는 응답','三拍搖擺與懸浮應答'],
['Campanillas suaves y órbita espaciosa','Leise Glocken und weite Umlaufbahn','Carillons discrets et orbite spacieuse','Sinos suaves e órbita espaçosa','静かなチャイムと広がる軌道','잔잔한 차임과 여유로운 궤도','輕柔鐘聲與寬廣軌道']]
for i,v in enumerate(themes):rows['face_theme_'+str(i)]=v
for index,locale in enumerate(locales):
 p=R/locale/'strings_face.xml';tree=ET.fromstring(p.read_text(encoding='utf-8'))
 values={e.attrib['name']:e.text or '' for e in tree.findall('string')}
 for key,translations in rows.items():values[key]=translations[index]
 output='<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <!-- UNVERIFIED_TRANSLATION: complete draft; native proofreading pending. -->\n'
 for key,value in values.items():
  value=html.escape(value,quote=False).replace("'",r"\'").replace('\n',r'\n')
  output+=f'    <string name="{key}">{value}</string>\n'
 p.write_text(output+'</resources>\n',encoding='utf-8')
print('Completed draft resources in 7 non-English locales; no system language settings changed.')
