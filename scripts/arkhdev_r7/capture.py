"""Bounded real POCO visual captures. UI only; no data access/reset or ad clicks."""
from pathlib import Path
import subprocess, sys, re, json, time, xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
E = ROOT / 'handover/arkhdev_r7_violet_ui/evidence_optional'
A = ['adb', '-s', 'df286ab3']
PACKAGE = 'com.arkhdev.kineticpendulum'

def adb(*args):
    p = subprocess.run(A + list(args), capture_output=True, timeout=30)
    assert p.returncode == 0, p.stderr.decode(errors='replace')
    return p.stdout

def tree():
    adb('shell', 'uiautomator', 'dump', '/sdcard/kinetic_r7_visual.xml')
    return ET.fromstring(adb('shell', 'cat', '/sdcard/kinetic_r7_visual.xml'))

def visible():
    return [dict(text=n.get('text'), desc=n.get('content-desc'), bounds=n.get('bounds'),
                 clickable=n.get('clickable')) for n in tree().iter('node')
            if n.get('text') or n.get('content-desc')]

def tap(label):
    current = tree()
    nodes = [n for n in current.iter('node') if n.get('content-desc') == label]
    if not nodes:
        nodes = [n for n in current.iter('node') if n.get('text') == label]
    assert len(nodes) == 1, (label, len(nodes))
    n = nodes[0]
    assert n.get('package') == PACKAGE, 'Never click SDK/system/other app nodes'
    b = list(map(int, re.findall(r'\d+', n.get('bounds'))))
    adb('shell', 'input', 'tap', str((b[0]+b[2])//2), str((b[1]+b[3])//2))

def capture(name):
    assert re.fullmatch('[a-z0-9_]+', name)
    E.mkdir(parents=True, exist_ok=True)
    # First resolve the actual route/idle accessibility tree. Taking screencap
    # immediately after a tap can still capture the outgoing route on this POCO.
    current = tree()
    time.sleep(.5)
    (E / (name + '.png')).write_bytes(adb('exec-out', 'screencap', '-p'))
    (E / (name + '.xml')).write_bytes(ET.tostring(current, encoding='utf-8'))
    print(name)

if __name__ == '__main__':
    if sys.argv[1] == 'tree': print(json.dumps(visible(), ensure_ascii=True, indent=2))
    elif sys.argv[1] == 'tap': tap(sys.argv[2])
    elif sys.argv[1] == 'capture': capture(sys.argv[2])
