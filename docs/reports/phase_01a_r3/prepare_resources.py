"""R3 resource catalog and WebP derivation. Run from workspace root with py -3."""
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
import json,hashlib,shutil
from xml.sax.saxutils import escape

rows = '''audio_preferences|Audio preferences
privacy_policy|Privacy policy
terms_service|Terms of service
open_source_licenses|Open-source licenses
about_app|About the app
make_it_yours|Make it yours.
settings_intro|A space tuned to you.
personalize|PERSONALIZE
preferences_section|Preferences
audio_section|Audio
audio_preferences_summary|Sound and volume for your melody
support_community|Support & community
share_friends|Share with friends
share_app_text|I am creating music from motion with Kinetic Music: Pendulum, an offline pendulum music app.
rate_app|Rate the app
store_unavailable|Available when the app launches on Google Play
legal_information|Legal & information
share_unavailable|No sharing app is available on this device.
current_melody|Current melody
audio_open_melody|Open a melody, then visit Settings to adjust its volume. Sound, root key and scale are available in the composer.
app_version|Version %1$s
alpha_info|Premium alpha. Four original synthesized instruments and local melody storage. Audio/video export is planned for a later version.
draft_review|DRAFT · OWNER REVIEW
legal_draft_notice|The final legal document is not published yet. The following English status notes are for this alpha build and await owner review.
expanded_player|EXPANDED PLAYER
show_controls|Show controls
expand_canvas|Expand canvas
home_hero_note|Find a rhythm. Follow the light.
start_something|FIND YOUR START
your_collection|YOUR COLLECTION'''
base=dict(line.split('|',1) for line in rows.splitlines())
translations={
'de-rDE': '''Audioeinstellungen|Datenschutzerklärung|Nutzungsbedingungen|Open-Source-Lizenzen|Über die App|Ganz nach dir.|Ein Raum für deinen Klang.|PERSONALISIEREN|Einstellungen|Audio|Klang und Lautstärke deiner Melodie|Support & Community|Mit Freunden teilen|Ich mache mit Kinetic Music: Pendulum Musik aus Bewegung. Die Pendel-Musik-App funktioniert offline.|App bewerten|Verfügbar nach dem Start bei Google Play|Rechtliches & Informationen|Auf diesem Gerät ist keine App zum Teilen verfügbar.|Aktuelle Melodie|Öffne eine Melodie und gehe zu den Einstellungen, um ihre Lautstärke anzupassen. Klang, Grundton und Tonleiter findest du im Composer.|Version %1$s|Premium-Alpha. Vier eigene synthetische Instrumente und lokale Melodiespeicherung. Audio- und Videoexport sind für eine spätere Version geplant.|ENTWURF · PRÜFUNG AUSSTEHEND|Das endgültige Rechtsdokument ist noch nicht veröffentlicht. Die folgenden englischen Hinweise gelten für diese Alpha-Version und warten auf die Prüfung durch den Eigentümer.|ERWEITERTER PLAYER|Regler anzeigen|Ansicht erweitern|Finde den Rhythmus. Folge dem Licht.|FINDE DEINEN ANFANG|DEINE SAMMLUNG''',
'fr-rFR': '''Préférences audio|Politique de confidentialité|Conditions d’utilisation|Licences open source|À propos de l’application|À votre image.|Un espace à votre écoute.|PERSONNALISER|Préférences|Audio|Son et volume de votre mélodie|Assistance et communauté|Partager avec des amis|Je crée de la musique à partir du mouvement avec Kinetic Music: Pendulum, une application musicale de pendules hors ligne.|Évaluer l’application|Disponible au lancement sur Google Play|Informations légales|Aucune application de partage disponible sur cet appareil.|Mélodie actuelle|Ouvrez une mélodie puis les réglages pour ajuster son volume. Le son, la tonalité et la gamme se règlent dans le compositeur.|Version %1$s|Version alpha premium. Quatre instruments synthétisés originaux et stockage local des mélodies. L’export audio et vidéo est prévu ultérieurement.|BROUILLON · À VALIDER|Le document juridique définitif n’est pas encore publié. Les notes suivantes en anglais concernent cette version alpha et attendent la validation du propriétaire.|LECTEUR ÉTENDU|Afficher les réglages|Agrandir la scène|Trouvez le rythme. Suivez la lumière.|TROUVEZ VOTRE DÉPART|VOTRE COLLECTION''',
'es-rES': '''Preferencias de audio|Política de privacidad|Términos del servicio|Licencias de código abierto|Acerca de la aplicación|A tu manera.|Un espacio a tu ritmo.|PERSONALIZAR|Preferencias|Audio|Sonido y volumen de tu melodía|Ayuda y comunidad|Compartir con amigos|Estoy creando música a partir del movimiento con Kinetic Music: Pendulum, una aplicación musical de péndulos sin conexión.|Valorar la aplicación|Disponible cuando se publique en Google Play|Información legal|No hay ninguna aplicación para compartir en este dispositivo.|Melodía actual|Abre una melodía y visita Ajustes para cambiar su volumen. El sonido, la nota raíz y la escala están en el compositor.|Versión %1$s|Alfa premium. Cuatro instrumentos sintetizados originales y almacenamiento local de melodías. La exportación de audio y vídeo llegará en una versión posterior.|BORRADOR · POR REVISAR|El documento legal definitivo aún no está publicado. Las siguientes notas en inglés corresponden a esta versión alfa y están pendientes de revisión del propietario.|REPRODUCTOR AMPLIADO|Mostrar controles|Ampliar lienzo|Encuentra el ritmo. Sigue la luz.|ENCUENTRA TU INICIO|TU COLECCIÓN''',
'ja-rJP': '''オーディオ設定|プライバシーポリシー|利用規約|オープンソースライセンス|アプリについて|自分らしい設定に。|あなたの音に合う空間。|カスタマイズ|環境設定|オーディオ|メロディの音と音量|サポートとコミュニティ|友達に共有|オフライン振り子音楽アプリ Kinetic Music: Pendulum で、動きから音楽を作っています。|アプリを評価|Google Play 公開後に利用可能|法的情報とアプリ情報|この端末に共有できるアプリがありません。|現在のメロディ|メロディを開いて設定に進むと音量を調整できます。音色、ルート音、音階はコンポーザーで変更できます。|バージョン %1$s|プレミアムアルファ版。独自の合成楽器4種類とメロディのローカル保存に対応。音声と動画の書き出しは今後のバージョンで提供予定です。|草案・オーナー確認待ち|正式な法的文書はまだ公開されていません。以下の英語の状況説明はこのアルファ版向けで、オーナーの確認待ちです。|拡大プレイヤー|コントロールを表示|キャンバスを拡大|リズムを見つけ、光をたどろう。|はじめの一音を|あなたのコレクション''',
'ko-rKR': '''오디오 설정|개인정보 처리방침|이용약관|오픈 소스 라이선스|앱 정보|나만의 설정.|내 소리에 맞춘 공간.|맞춤 설정|환경 설정|오디오|멜로디의 소리와 음량|지원 및 커뮤니티|친구와 공유|오프라인 진자 음악 앱 Kinetic Music: Pendulum으로 움직임에서 음악을 만들고 있어요.|앱 평가|Google Play 출시 후 이용 가능|법률 및 정보|이 기기에 공유 앱이 없습니다.|현재 멜로디|멜로디를 연 뒤 설정에서 음량을 조절하세요. 음색, 기본음, 음계는 작곡 화면에서 바꿀 수 있습니다.|버전 %1$s|프리미엄 알파. 독자적인 합성 악기 4종과 로컬 멜로디 저장 기능을 제공합니다. 오디오 및 동영상 내보내기는 추후 버전에 제공될 예정입니다.|초안 · 소유자 검토 대기|최종 법률 문서는 아직 게시되지 않았습니다. 다음 영문 안내는 이 알파 빌드에 해당하며 소유자의 검토를 기다리고 있습니다.|확장 플레이어|컨트롤 표시|캔버스 확장|리듬을 찾고 빛을 따라가세요.|시작을 찾아보세요|내 컬렉션''',
'pt-rBR': '''Preferências de áudio|Política de privacidade|Termos de serviço|Licenças de código aberto|Sobre o aplicativo|Do seu jeito.|Um espaço no seu ritmo.|PERSONALIZAR|Preferências|Áudio|Som e volume da sua melodia|Suporte e comunidade|Compartilhar com amigos|Estou criando música a partir do movimento com Kinetic Music: Pendulum, um app musical de pêndulos que funciona offline.|Avaliar o aplicativo|Disponível após o lançamento no Google Play|Informações legais|Nenhum aplicativo de compartilhamento disponível neste dispositivo.|Melodia atual|Abra uma melodia e acesse Configurações para ajustar o volume. O som, a nota fundamental e a escala ficam no compositor.|Versão %1$s|Alfa premium. Quatro instrumentos sintetizados originais e armazenamento local de melodias. A exportação de áudio e vídeo está prevista para uma versão futura.|RASCUNHO · EM REVISÃO|O documento jurídico final ainda não foi publicado. As notas abaixo, em inglês, se referem a esta versão alfa e aguardam revisão do proprietário.|PLAYER EXPANDIDO|Mostrar controles|Expandir tela|Encontre o ritmo. Siga a luz.|ENCONTRE SEU COMEÇO|SUA COLEÇÃO''',
'b+zh+Hant': '''音訊偏好設定|隱私權政策|服務條款|開放原始碼授權|關於應用程式|打造專屬風格。|為你調整的音樂空間。|個人化|偏好設定|音訊|旋律的音色與音量|支援與社群|與朋友分享|我正在使用離線擺錘音樂應用程式 Kinetic Music: Pendulum，將動作化為音樂。|評價應用程式|於 Google Play 上架後開放|法律與資訊|此裝置沒有可分享的應用程式。|目前的旋律|開啟旋律後，前往設定調整音量。音色、根音及音階可在作曲畫面中調整。|版本 %1$s|進階 Alpha 版，提供四種原創合成樂器及本機旋律儲存。音訊與影片匯出預計於後續版本提供。|草案・待擁有者審核|正式法律文件尚未發布。以下英文狀態說明適用於此 Alpha 版本，仍待擁有者審核。|擴展播放器|顯示控制項|展開畫布|找到節奏，跟隨光芒。|尋找你的起點|你的收藏'''
}
res=Path('app/src/main/res')
for lang,vals in [('',list(base.values()))]+[(l,t.split('|')) for l,t in translations.items()]:
 assert len(vals)==len(base),(lang,len(vals),len(base))
 entries=[]
 for key,value in zip(base,vals):
  value=escape(value).replace("'",r"\'")
  entries.append(f'    <string name="{key}">{value}</string>')
 path=res/('values'+('-'+lang if lang else ''))/'strings_r3.xml'
 path.write_text('<?xml version="1.0" encoding="utf-8"?>\n<!-- R3: draft translations; native-speaker review pending. -->\n<resources>\n'+'\n'.join(entries)+'\n</resources>\n',encoding='utf-8')

generated=Path(r'C:\Users\apinkkoo\.codex\generated_images\01a1cf75-fc62-71c3-ba6b-1a1f5d82ecc4')
items=[('r3_home_hero','exec-8920eb47-fa87-4ebd-bd8a-cc4cc7325cf1.png',(960,640)),
       ('r3_library_atmosphere','exec-b59f998d-5483-47e0-9df8-0d9b37cb7288.png',(720,480)),
       ('r3_settings_atmosphere','exec-21fb0800-31e9-4f48-8ab6-a70c0f4a3df4.png',(720,480))]
export=Path('design/export/webp/phase_01a_r3');export.mkdir(parents=True,exist_ok=True)
inventory=[]
for name,source,size in items:
 original=Image.open(generated/source).convert('RGB')
 master=export/(name+'_master.webp');original.save(master,'WEBP',quality=92,method=6)
 runtime=res/'drawable-nodpi'/(name+'.webp')
 ImageOps.fit(original,size,method=Image.Resampling.LANCZOS).save(runtime,'WEBP',quality=82,method=6)
 for path in (master,runtime):
  im=Image.open(path);data=path.read_bytes()
  inventory.append(dict(path=path.as_posix(),bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),width=im.width,height=im.height,format=im.format,quality=92 if path==master else 82,source_sha256=hashlib.sha256((generated/source).read_bytes()).hexdigest()))
Path('docs/reports/phase_01a_r3/ASSET_REGISTER.json').write_text(json.dumps(inventory,indent=2),encoding='utf-8')
print('30 strings x 8 catalogs; runtime artwork',sum(v['bytes'] for v in inventory if 'drawable' in v['path']),'bytes')

assets=Path('app/src/main/assets/information');assets.mkdir(parents=True,exist_ok=True)
(assets/'privacy_status.txt').write_text('''PRIVACY DOCUMENT STATUS — ALPHA / OWNER REVIEW

The final privacy policy has not been supplied or approved. This screen is a factual implementation summary, not a published privacy policy.

This debug build stores saved melody configurations in a local Room database. Onboarding and language preferences remain on the device. The manifest requests no internet, camera or microphone permission, and disables Android backup. There is no account, advertising or analytics SDK in this build.

“Share with friends” opens the Android sharesheet with an app-introduction message. No melody or media is attached; the selected receiving app handles the message under its own policies.

Deleting a creation removes that saved database entry. Android app-data removal and uninstall are managed by the operating system. Device-level backups or sharing performed outside this app are outside this summary.

Owner action before release: publish reviewed policy, operator/contact details, retention/deletion disclosures and applicable store declarations. Recheck disclosures if permissions or dependencies change.
''',encoding='utf-8')
(assets/'terms_status.txt').write_text('''TERMS DOCUMENT STATUS — ALPHA / OWNER REVIEW

The final terms of service have not been supplied or approved. No binding terms, acceptance checkbox or invented legal agreement are presented here.

This private debug alpha currently supports original synthesized music, native visuals and local editable melody storage. Export, store distribution and later camera features require separate implementation and review.

Owner action before release: supply and review the terms, operator identity, contact/support channel, permitted-use and intellectual-property terms, and any applicable consumer and jurisdiction provisions.
''',encoding='utf-8')
