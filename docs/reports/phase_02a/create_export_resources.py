"""Author resource catalogs. All seven translations are UNVERIFIED_TRANSLATION."""
from pathlib import Path
from xml.sax.saxutils import escape

BASE = {
 'export_action':'Export', 'export_title':'Export Audio', 'export_audio_badge':'YOUR MUSIC, READY TO GO',
 'export_intro':'Give your melody a file.', 'export_filename':'File name',
 'export_extension':'.wav', 'export_name_hint':'Use a name without / \\ : * ? " < > | (up to 64 characters).',
 'export_duration':'Playback duration', 'export_seconds':'%1$d s',
 'export_format':'WAV • PCM 16-bit • 48 kHz',
 'export_dual_mono':'Dual mono stereo • identical left and right channels',
 'export_size':'Estimated size: %1$s MB', 'export_location':'Music/Kinetic Music/',
 'export_foreground_policy':'Keep this app open while exporting. Leaving the app cancels the export safely.',
 'export_snapshot_note':'Exports your current edits from the beginning. Saving a WAV does not save or change your composition.',
 'export_start':'Export WAV', 'export_choose_location':'Save to chosen location',
 'export_rendering':'Rendering your music', 'export_saving':'Verifying and saving',
 'export_percent':'%1$d%%', 'export_time_progress':'%1$d s rendered / %2$d s total',
 'export_success':'Your music is ready.', 'export_play':'Play / Open', 'export_share':'Share',
 'export_another':'Export another', 'export_done':'Done',
 'export_chosen_location':'Your chosen document location',
 'export_saved_note':'Saved as an audio file. Your editable composition is unchanged.',
 'export_cancelled':'Export cancelled', 'export_cancelled_body':'No completed WAV was published. Your composition is safe.',
 'export_background_cancelled':'Export cancelled because the app left the foreground. Keep the app open and try again.',
 'export_error':'Could not export audio', 'export_retry':'Try again',
 'export_write_error':'Check available storage and access to the destination, then try again.',
 'export_cleanup_error':'The destination could not remove the incomplete file. Check the chosen location and remove that incomplete export before retrying.',
 'export_picker_error':'No document picker is available. Try Export WAV to save to Music instead.',
 'export_no_player':'No audio player is available. Use Share to open this WAV in another app.',
 'export_open_error':'Could not open this file. It may have moved or been deleted.',
 'export_summary':'%1$d balls • %2$d BPM • %3$s',
 'export_playback_policy':'Live playback pauses when export begins. Your position is kept; tap Play in Composer afterward to resume.',
 'export_loading_headline':'Shaping your sound.',
 'export_result_badge':'WAV SAVED',
}
# Compact ordered translation tables, matching selected keys exactly. Technical format
# labels, placeholders and filesystem path remain invariant; no UI review labels.
KEYS = 'export_action export_title export_audio_badge export_intro export_filename export_name_hint export_duration export_dual_mono export_size export_foreground_policy export_snapshot_note export_start export_choose_location export_rendering export_saving export_time_progress export_success export_play export_share export_another export_done export_chosen_location export_saved_note export_cancelled export_cancelled_body export_background_cancelled export_error export_retry export_write_error export_cleanup_error export_picker_error export_no_player export_open_error export_summary'.split()
TABLES = {
'values-de-rDE': '''Exportieren
Audio exportieren
DEINE MUSIK ZUM MITNEHMEN
Deine Melodie als Datei.
Dateiname
Name ohne / \\ : * ? " < > | verwenden (bis zu 64 Zeichen).
Wiedergabedauer
Dual-Mono-Stereo • identischer linker und rechter Kanal
Geschätzte Größe: %1$s MB
App beim Export geöffnet lassen. Beim Verlassen wird der Export sicher abgebrochen.
Exportiert aktuelle Änderungen von Anfang an. Eine WAV-Datei speichert oder ändert die Komposition nicht.
WAV exportieren
Speicherort auswählen
Musik wird gerendert
Prüfen und speichern
%1$d s gerendert / %2$d s gesamt
Deine Musik ist bereit.
Abspielen / Öffnen
Teilen
Weitere Datei exportieren
Fertig
Gewählter Dokumentspeicherort
Als Audiodatei gespeichert. Die bearbeitbare Komposition bleibt unverändert.
Export abgebrochen
Keine fertige WAV-Datei veröffentlicht. Deine Komposition ist sicher.
Export abgebrochen, da die App verlassen wurde. App geöffnet lassen und erneut versuchen.
Audioexport fehlgeschlagen
Erneut versuchen
Freien Speicher und Zugriff auf den Speicherort prüfen, dann erneut versuchen.
Die unvollständige Datei konnte nicht entfernt werden. Diese Exportdatei am Speicherort vor einem neuen Versuch entfernen.
Keine Dateiauswahl verfügbar. Mit WAV exportieren stattdessen unter Music speichern.
Kein Audioplayer verfügbar. WAV-Datei über Teilen in einer anderen App öffnen.
Datei konnte nicht geöffnet werden. Sie wurde möglicherweise verschoben oder gelöscht.
%1$d Kugeln • %2$d BPM • %3$s''',
'values-fr-rFR': '''Exporter
Exporter un audio
VOTRE MUSIQUE À EMPORTER
Votre mélodie dans un fichier.
Nom du fichier
Utilisez un nom sans / \\ : * ? " < > | (64 caractères maximum).
Durée de lecture
Stéréo dual mono • canaux gauche et droit identiques
Taille estimée : %1$s Mo
Gardez cette application ouverte pendant l’export. Quitter l’application annule l’export en toute sécurité.
Exporte vos modifications depuis le début. Enregistrer un WAV ne sauvegarde ni ne modifie la composition.
Exporter le WAV
Choisir un emplacement
Rendu de votre musique
Vérification et enregistrement
%1$d s traitées / %2$d s au total
Votre musique est prête.
Lire / Ouvrir
Partager
Exporter un autre fichier
Terminé
Emplacement du document choisi
Enregistré en fichier audio. Votre composition modifiable reste inchangée.
Export annulé
Aucun WAV terminé publié. Votre composition est conservée.
Export annulé car l’application a quitté le premier plan. Gardez-la ouverte et réessayez.
Impossible d’exporter l’audio
Réessayer
Vérifiez l’espace disponible et l’accès à la destination, puis réessayez.
Impossible de supprimer le fichier incomplet. Vérifiez la destination et retirez cet export incomplet avant de réessayer.
Aucun sélecteur de documents disponible. Utilisez Exporter le WAV pour enregistrer dans Music.
Aucun lecteur audio disponible. Utilisez Partager pour ouvrir ce WAV dans une autre application.
Impossible d’ouvrir le fichier. Il a peut-être été déplacé ou supprimé.
%1$d billes • %2$d BPM • %3$s''',
'values-es-rES': '''Exportar
Exportar audio
TU MÚSICA LISTA PARA LLEVAR
Tu melodía en un archivo.
Nombre del archivo
Usa un nombre sin / \\ : * ? " < > | (hasta 64 caracteres).
Duración de reproducción
Estéreo dual mono • canales izquierdo y derecho idénticos
Tamaño estimado: %1$s MB
Mantén la aplicación abierta durante la exportación. Salir cancela la exportación de forma segura.
Exporta los cambios actuales desde el principio. Guardar un WAV no guarda ni cambia la composición.
Exportar WAV
Elegir ubicación
Procesando tu música
Verificando y guardando
%1$d s procesados / %2$d s en total
Tu música está lista.
Reproducir / Abrir
Compartir
Exportar otro archivo
Listo
Ubicación del documento elegida
Guardado como archivo de audio. Tu composición editable no ha cambiado.
Exportación cancelada
No se publicó ningún WAV completo. Tu composición está a salvo.
Exportación cancelada porque la aplicación salió del primer plano. Mantenla abierta e inténtalo de nuevo.
No se pudo exportar el audio
Reintentar
Comprueba el espacio disponible y el acceso al destino e inténtalo de nuevo.
No se pudo eliminar el archivo incompleto. Revisa el destino y elimina esa exportación incompleta antes de reintentar.
No hay selector de documentos. Usa Exportar WAV para guardar en Music.
No hay reproductor de audio. Usa Compartir para abrir el WAV en otra aplicación.
No se pudo abrir el archivo. Puede que se haya movido o eliminado.
%1$d bolas • %2$d BPM • %3$s''',
'values-ja-rJP': '''書き出す
オーディオを書き出す
音楽を持ち出そう
メロディーをファイルに。
ファイル名
/ \\ : * ? " < > | を含まない名前を入力してください（64文字以内）。
再生時間
デュアルモノステレオ • 左右のチャンネルは同一です
推定サイズ：%1$s MB
書き出し中はアプリを開いたままにしてください。アプリを離れると安全にキャンセルされます。
現在の編集内容を先頭から書き出します。WAVの保存で作品が保存・変更されることはありません。
WAVを書き出す
保存先を選ぶ
音楽をレンダリング中
確認して保存中
%1$d秒処理済み / 合計%2$d秒
音楽の準備ができました。
再生 / 開く
共有
別のファイルを書き出す
完了
選択したドキュメントの保存先
音声ファイルとして保存しました。編集可能な作品は変更されていません。
書き出しをキャンセルしました
完成したWAVは公開されていません。作品は保持されています。
アプリが前面から離れたため書き出しをキャンセルしました。開いたまま再試行してください。
オーディオを書き出せませんでした
再試行
保存先の空き容量とアクセス権を確認し、再試行してください。
未完成のファイルを削除できませんでした。保存先でその未完成の書き出しファイルを削除してから再試行してください。
ドキュメント選択アプリがありません。「WAVを書き出す」でMusicに保存してください。
音声プレーヤーがありません。「共有」で別のアプリからWAVを開いてください。
ファイルを開けませんでした。移動または削除された可能性があります。
%1$d個のボール • %2$d BPM • %3$s''',
'values-ko-rKR': '''내보내기
오디오 내보내기
음악을 파일로 간직하세요
멜로디를 파일로 만드세요.
파일 이름
/ \\ : * ? " < > | 없는 이름을 사용하세요(최대 64자).
재생 시간
듀얼 모노 스테레오 • 좌우 채널이 동일합니다
예상 크기: %1$s MB
내보내는 동안 앱을 열어 두세요. 앱을 벗어나면 내보내기가 안전하게 취소됩니다.
현재 편집 내용을 처음부터 내보냅니다. WAV 저장은 작품을 저장하거나 변경하지 않습니다.
WAV 내보내기
저장 위치 선택
음악 렌더링 중
확인 및 저장 중
%1$d초 처리됨 / 총 %2$d초
음악이 준비되었습니다.
재생 / 열기
공유
다른 파일 내보내기
완료
선택한 문서 위치
오디오 파일로 저장되었습니다. 편집 가능한 작품은 변경되지 않았습니다.
내보내기 취소됨
완성된 WAV가 게시되지 않았습니다. 작품은 안전합니다.
앱이 전면에서 벗어나 내보내기가 취소되었습니다. 앱을 열어 두고 다시 시도하세요.
오디오를 내보낼 수 없습니다
다시 시도
남은 저장 공간과 대상 위치 접근 권한을 확인한 후 다시 시도하세요.
미완성 파일을 삭제하지 못했습니다. 다시 시도하기 전에 대상 위치에서 해당 미완성 파일을 삭제하세요.
문서 선택기가 없습니다. WAV 내보내기로 Music에 저장하세요.
오디오 플레이어가 없습니다. 공유로 다른 앱에서 WAV를 여세요.
파일을 열 수 없습니다. 이동되거나 삭제되었을 수 있습니다.
공 %1$d개 • %2$d BPM • %3$s''',
'values-pt-rBR': '''Exportar
Exportar áudio
SUA MÚSICA PRONTA PARA LEVAR
Sua melodia em um arquivo.
Nome do arquivo
Use um nome sem / \\ : * ? " < > | (até 64 caracteres).
Duração da reprodução
Estéreo dual mono • canais esquerdo e direito idênticos
Tamanho estimado: %1$s MB
Mantenha o aplicativo aberto durante a exportação. Sair cancela a exportação com segurança.
Exporta as edições atuais desde o início. Salvar um WAV não salva nem altera a composição.
Exportar WAV
Escolher local
Renderizando sua música
Verificando e salvando
%1$d s processados / %2$d s no total
Sua música está pronta.
Reproduzir / Abrir
Compartilhar
Exportar outro arquivo
Concluído
Local do documento escolhido
Salvo como arquivo de áudio. Sua composição editável permanece intacta.
Exportação cancelada
Nenhum WAV concluído foi publicado. Sua composição está segura.
Exportação cancelada porque o aplicativo saiu do primeiro plano. Mantenha-o aberto e tente novamente.
Não foi possível exportar o áudio
Tentar novamente
Verifique o espaço disponível e o acesso ao destino e tente novamente.
Não foi possível remover o arquivo incompleto. Verifique o destino e remova essa exportação incompleta antes de tentar novamente.
Nenhum seletor de documentos disponível. Use Exportar WAV para salvar em Music.
Nenhum reprodutor de áudio disponível. Use Compartilhar para abrir o WAV em outro aplicativo.
Não foi possível abrir o arquivo. Ele pode ter sido movido ou excluído.
%1$d bolas • %2$d BPM • %3$s''',
'values-b+zh+Hant': '''匯出
匯出音訊
隨身帶走你的音樂
將旋律化為檔案。
檔案名稱
請使用不含 / \\ : * ? " < > | 的名稱（最多64個字元）。
播放長度
雙單聲道立體聲 • 左右聲道相同
預估大小：%1$s MB
匯出時請保持此應用程式開啟。離開應用程式將安全取消匯出。
從開頭匯出目前的編輯內容。儲存WAV不會儲存或變更作品。
匯出WAV
選擇儲存位置
正在算繪音樂
正在驗證並儲存
已處理%1$d秒 / 共%2$d秒
音樂已準備就緒。
播放 / 開啟
分享
匯出另一個檔案
完成
所選的文件位置
已儲存為音訊檔案。可編輯的作品維持不變。
已取消匯出
未發布完成的WAV。你的作品已保留。
應用程式離開前景，因此已取消匯出。請保持開啟並重試。
無法匯出音訊
重試
請確認可用儲存空間與目的地存取權限後重試。
目的地無法移除未完成的檔案。請先到所選位置移除該未完成的匯出檔案再重試。
沒有可用的文件選擇器。請使用「匯出WAV」儲存至Music。
沒有可用的音訊播放器。請使用「分享」在其他應用程式開啟WAV。
無法開啟檔案。檔案可能已移動或刪除。
%1$d個球 • %2$d BPM • %3$s'''
}

def main():
    root=Path(__file__).resolve().parents[3]/'app/src/main/res'
    for folder in ['values',*TABLES]:
        catalog=BASE.copy()
        if folder in TABLES:
            values=TABLES[folder].splitlines(); assert len(values)==len(KEYS),(folder,len(values),len(KEYS))
            catalog.update(zip(KEYS,values))
            catalog['export_playback_policy']={
                'values-de-rDE':'Die Wiedergabe pausiert beim Exportstart. Die Position bleibt erhalten. Danach im Composer mit Abspielen fortsetzen.',
                'values-fr-rFR':'La lecture est mise en pause au début de l’export. La position est conservée. Appuyez ensuite sur Lire dans le compositeur.',
                'values-es-rES':'La reproducción se pausa al iniciar la exportación. Se conserva la posición. Después, pulsa Reproducir en el compositor.',
                'values-ja-rJP':'書き出し開始時に再生を一時停止します。再生位置は保持されます。完了後、作曲画面で「再生」を押して再開してください。',
                'values-ko-rKR':'내보내기를 시작하면 재생이 일시 중지됩니다. 재생 위치는 유지됩니다. 완료 후 작곡 화면에서 재생을 눌러 계속하세요.',
                'values-pt-rBR':'A reprodução pausa ao iniciar a exportação. A posição é mantida. Depois, toque em Reproduzir no compositor para continuar.',
                'values-b+zh+Hant':'開始匯出時會暫停播放，並保留播放位置。完成後請在作曲畫面點選「播放」繼續。',
            }[folder]
            headline,badge={
                'values-de-rDE':('Dein Klang nimmt Form an.','WAV GESPEICHERT'),
                'values-fr-rFR':('Votre son prend forme.','WAV ENREGISTRÉ'),
                'values-es-rES':('Tu sonido toma forma.','WAV GUARDADO'),
                'values-ja-rJP':('音楽をかたちに。','WAVを保存しました'),
                'values-ko-rKR':('사운드를 완성하고 있어요.','WAV 저장됨'),
                'values-pt-rBR':('Seu som ganhando forma.','WAV SALVO'),
                'values-b+zh+Hant':('讓聲音逐漸成形。','WAV已儲存'),
            }[folder]
            catalog.update(export_loading_headline=headline,export_result_badge=badge)
        lines=['<?xml version="1.0" encoding="utf-8"?>','<resources>',
            '    <!-- '+('English source; owner copy review pending.' if folder=='values' else 'UNVERIFIED_TRANSLATION: draft, no native-speaker proofreading.')+' -->']
        for k,v in catalog.items():
            v=escape(v).replace('\\','\\\\').replace("'","\\'").replace('"','\\"')
            lines.append(f'    <string name="{k}">{v}</string>')
        lines.append('</resources>')
        (root/folder/'strings_export.xml').write_text('\n'.join(lines)+'\n',encoding='utf8')
    print(f'{len(BASE)} keys × 8 catalogs')
if __name__=='__main__': main()
