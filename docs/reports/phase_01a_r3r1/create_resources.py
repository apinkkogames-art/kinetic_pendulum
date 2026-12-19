"""Generate bounded phase resource catalogs; draft translations require owner proofreading."""
from pathlib import Path
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parents[3]
PATTERNS=['Pendulum','Half Disc','Disc','Bounding','Wave','Spiral','Roundabout','Tunnel','Orbit','Flower','Star','Heart','Infinity','Spoke','Fan','Aurora Ribbon','Lissajous Loom','Tidal Interference','Helix Bloom']
PALETTES=['Hyper Magenta Drive','Laser Cyan','Ultraviolet','Gold Pulse','Aurora Gradient','Rainbow Spectrum','Pastel Dream','Monochrome Glow']
PROGRAMS=['Piano','Electric Piano','Music Box','Celesta','Jal Tarang','Kalimba','Marimba','Xylophone','Glockenspiel','Tubular Bells','Steel Drum','Harp','Guitar','Koto','Sitar','Pizzicato Strings','Flute','Tabla','Synth','Warm Glass']
PRESETS=['Magenta Current','Glass Garden','Violet Cascade','Cyan Constellation','Amber Horizon','Silver Dial','Bouncing Copper','Porcelain Spiral','Carousel Keys','Velvet Passage','Stellar Chimes','Carmine Strings','Endless Breath','Radial Resonance','Double Sun','Aurora Plucks','Woven Silk','Tidal Raga','Helix Pizzicato']
DESCRIPTIONS=['A harmonic fan with resonant piano.','Pastel petals with delicate music-box notes.','Flowing purple waves and warm thumb-piano plucks.','Cyan orbital arcs with low glass resonance.','Golden half-circle sweeps and electric keys.','A silver dial with shimmering celesta.','Reflected copper paths with rounded wooden bars.','Water-bright resonances tracing a slow spiral.','Counter-rotating rings with crisp wooden notes.','Layers of violet depth with a warm synth.','A radial star with bright metal chimes.','Flowing heart paths and gentle harp strings.','A breathing figure eight with a soft flute.','Silver spokes with long bell resonance.','Twin fans and a bright steel-pan groove.','Parallel aurora ribbons with guitar plucks.','Woven crossings with a sharp koto attack.','Crossing wavefronts with buzzing string resonance.','Layered helices with short string plucks.']
def key(s): return s.lower().replace(' ','_')
base={'r3r1_synthetic_note':'20 original modeled instruments',
      'r3r1_library_note':'19 original presets. Make every pattern your own.',
      'r3r1_media_level':'Android media volume: %1$d / %2$d',
      'r3r1_media_hint':'If playback is quiet, check Android media volume and your output device.',
      'r3r1_animation':'Animation','r3r1_instrument':'Instrument','r3r1_palette':'Color Palette',
      'r3r1_audition':'Audition selected instrument','r3r1_done':'Done',
      'r3r1_audition_note':'Choose a modeled voice, then audition a short phrase. During playback the phrase joins the melody.',
      'r3r1_tabla_note':'Tabla is a tuned membrane and noise model; score notes select a narrow drum register.',
      'r3r1_visual_note':'Kinetic music animation · colors stay assigned to each ball.',
      'r3r1_all':'All','r3r1_relax':'Relax','r3r1_groove':'Groove','r3r1_hypnotic':'Hypnotic','r3r1_classic':'Classic'}
for group,values in [('pattern',PATTERNS),('palette',PALETTES),('program',PROGRAMS)]:
    for name in values: base['r3r1_'+group+'_'+key(name)]=name
for i,(name,desc) in enumerate(zip(PRESETS,DESCRIPTIONS)):
    if i>=4: base[f'r3r1_preset_{i}']=name
    base[f'r3r1_desc_{i}']=desc
translations={
 'values-de-rDE': ['Animation','Instrument','Farbpalette','Ausgewähltes Instrument anhören','Fertig','Alle','Entspannung','Groove','Hypnotisch','Klassisch'],
 'values-es-rES': ['Animación','Instrumento','Paleta de colores','Escuchar instrumento seleccionado','Listo','Todos','Relax','Ritmo','Hipnótico','Clásico'],
 'values-fr-rFR': ['Animation','Instrument','Palette de couleurs','Écouter cet instrument','Terminé','Tout','Détente','Groove','Hypnotique','Classique'],
 'values-ja-rJP': ['アニメーション','楽器','カラーパレット','選択した楽器を試聴','完了','すべて','リラックス','グルーヴ','催眠的','クラシック'],
 'values-ko-rKR': ['애니메이션','악기','색상 팔레트','선택한 악기 미리 듣기','완료','전체','휴식','그루브','최면','클래식'],
 'values-pt-rBR': ['Animação','Instrumento','Paleta de cores','Ouvir instrumento selecionado','Concluído','Todos','Relaxar','Groove','Hipnótico','Clássico'],
 'values-b+zh+Hant': ['動畫','樂器','調色盤','試聽所選樂器','完成','全部','放鬆','律動','催眠','經典']}
controls=['animation','instrument','palette','audition','done','all','relax','groove','hypnotic','classic']
if __name__=='__main__':
    for locale in ['values',*translations]:
        values=base.copy()
        if locale in translations: values.update({'r3r1_'+k:v for k,v in zip(controls,translations[locale])})
        text='<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
        if locale!='values': text+='    <!-- UNVERIFIED_TRANSLATION: generated controls; proper names/copy remain English drafts pending native review. -->\n'
        for k,v in values.items(): text+=f'    <string name="{k}">{escape(v).replace(chr(39),chr(92)+chr(39))}</string>\n'
        text+='</resources>\n'
        (ROOT/'app/src/main/res'/locale/'strings_r3r1.xml').write_text(text,encoding='utf-8')
    print('Wrote 8 bounded resource catalogs,',len(base),'strings each')
