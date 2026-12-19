"""Bounded R2 resource additions. Seven non-English catalogs remain UNVERIFIED_TRANSLATION."""
from pathlib import Path
import re
from xml.sax.saxutils import escape

# Order: Piano, Music Box, Kalimba, Warm Glass, Master volume, synth provenance, live policy,
# and the four revised preset descriptions. Candidate translations, no external service.
catalogs = {
    'values': ['Piano','Music Box','Kalimba','Warm Glass','Master volume',
        'Four original synthesized instruments', 'Changes play live. Release to finish your edit.',
        'Eight piano voices trace a gentle pentatonic arch.', 'Six music-box voices in a spacious major scale.',
        'Ten kalimba voices weave a flowing minor cascade.', 'Twelve warm glass voices with interlocking rhythms.'],
    'values-de-rDE': ['Klavier','Spieluhr','Kalimba','Warmes Glas','Gesamtlautstärke',
        'Vier eigenständig synthetisierte Instrumente','Änderungen wirken sofort. Zum Abschließen loslassen.',
        'Acht Klavierstimmen in einem sanften pentatonischen Bogen.','Sechs Spieluhrstimmen in einer weiten Dur-Tonleiter.',
        'Zehn Kalimbastimmen in einer fließenden Moll-Kaskade.','Zwölf warme Glasstimmen mit verflochtenen Rhythmen.'],
    'values-fr-rFR': ['Piano','Boîte à musique','Kalimba','Verre chaleureux','Volume général',
        'Quatre instruments de synthèse originaux','Les changements sont immédiats. Relâchez pour terminer.',
        'Huit voix de piano dessinent un arc pentatonique doux.','Six voix de boîte à musique dans une gamme majeure aérée.',
        'Dix voix de kalimba tissent une cascade mineure fluide.','Douze voix de verre aux rythmes entrelacés.'],
    'values-es-rES': ['Piano','Caja de música','Kalimba','Cristal cálido','Volumen general',
        'Cuatro instrumentos sintetizados originales','Los cambios suenan al instante. Suelta para terminar.',
        'Ocho voces de piano trazan un suave arco pentatónico.','Seis voces de caja de música en una escala mayor espaciosa.',
        'Diez voces de kalimba tejen una cascada menor fluida.','Doce voces de cristal cálido con ritmos entrelazados.'],
    'values-ja-rJP': ['ピアノ','オルゴール','カリンバ','ウォームグラス','マスター音量',
        '独自に合成した4種類の楽器','変更はすぐに反映されます。指を離すと編集が確定します。',
        '8つのピアノの音が穏やかな五音音階の弧を描きます。','6つのオルゴールの音が広がりのある長音階を奏でます。',
        '10のカリンバの音が流れるような短音階を織りなします。','12の温かいグラス音がリズムを重ねます。'],
    'values-ko-rKR': ['피아노','오르골','칼림바','따뜻한 글라스','전체 음량',
        '직접 합성한 네 가지 악기','변경 사항이 즉시 반영됩니다. 손을 떼면 편집이 확정됩니다.',
        '여덟 피아노 음색이 부드러운 오음계의 곡선을 그립니다.','여섯 오르골 음색이 여유로운 장음계를 연주합니다.',
        '열 칼림바 음색이 흐르는 단음계를 엮습니다.','열두 따뜻한 글라스 음색이 리듬을 겹칩니다.'],
    'values-pt-rBR': ['Piano','Caixa de música','Kalimba','Vidro suave','Volume geral',
        'Quatro instrumentos sintetizados originais','As mudanças são imediatas. Solte para concluir a edição.',
        'Oito vozes de piano traçam um arco pentatônico suave.','Seis vozes de caixa de música em uma escala maior espaçosa.',
        'Dez vozes de kalimba tecem uma cascata menor fluida.','Doze vozes de vidro suave com ritmos entrelaçados.'],
    'values-b+zh+Hant': ['鋼琴','音樂盒','卡林巴琴','暖玻璃音','主音量',
        '四種原創合成樂器','變更會即時生效。放開即可完成編輯。',
        '八個鋼琴聲部描繪柔和的五聲音階弧線。','六個音樂盒聲部奏出寬廣的大調音階。',
        '十個卡林巴琴聲部交織流動的小調音階。','十二個溫暖玻璃聲部交織節奏。'],
}
keys=['piano','music_box','kalimba','warm_glass','master_volume','synthetic_note','edit_policy',
      'template_one_desc','template_two_desc','template_three_desc','template_four_desc']
for directory, values in catalogs.items():
    p=Path('app/src/main/res')/directory/'strings.xml'
    assert p.exists(),p
    s=p.read_text(encoding='utf-8')
    for key, value in zip(keys,values):
        entry=f'    <string name="{key}">{escape(value).replace(chr(39),chr(92)+chr(39))}</string>'
        if f'name="{key}"' in s:
            s=re.sub(r'    <string name="'+key+r'"[^>]*>.*?</string>',lambda _:entry,s)
        else: s=s.replace('</resources>',entry+'\n</resources>')
    if directory!='values' and 'R2: UNVERIFIED_TRANSLATION' not in s:
        s=s.replace('<resources>','<resources>\n    <!-- R2: UNVERIFIED_TRANSLATION; native speaker review pending. -->')
    p.write_text(s,encoding='utf-8')
