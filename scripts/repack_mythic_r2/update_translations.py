"""Write Android rating resources as UTF-8 without passing Unicode through a shell pipe."""
from pathlib import Path
import re
R=Path(__file__).resolve().parents[2]
labels={
    'values':('Rate us','No app is available to open the store page.'),
    'values-de-rDE':('Bewerte uns','Keine App zum Öffnen der Store-Seite verfügbar.'),
    'values-fr-rFR':('Évaluez-nous','Aucune application ne permet d’ouvrir la page de la boutique.'),
    'values-es-rES':('Valóranos','No hay ninguna aplicación disponible para abrir la página de la tienda.'),
    'values-ja-rJP':('アプリを評価','ストアページを開けるアプリがありません。'),
    'values-ko-rKR':('평가하기','스토어 페이지를 열 수 있는 앱이 없습니다.'),
    'values-pt-rBR':('Avalie-nos','Nenhum aplicativo disponível para abrir a página da loja.'),
    'values-b+zh+Hant':('為我們評分','沒有可開啟商店頁面的應用程式。')}
for folder,(label,error) in labels.items():
    p=R/'app/src/main/res'/folder/'strings_r3.xml'
    s=p.read_text(encoding='utf-8')
    for key,value in [('rate_app',label),('rate_unavailable',error)]:
        pattern=r'(<string name="'+key+r'">).*?(</string>)'
        assert re.search(pattern,s),key
        s=re.sub(pattern,lambda m:m[1]+value+m[2],s)
    p.write_text(s,encoding='utf-8',newline='\n')
print('Eight rating locales written as UTF-8.')
