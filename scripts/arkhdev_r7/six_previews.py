"""Six actual UI surfaces, no saving or camera recording, no owner data reads."""
import sys, time
from capture import adb, tap, capture, visible

prefix = sys.argv[1]
assert prefix in ('before','after')
capture(prefix+'_home')
tap('Face Music\nCamera'); time.sleep(1.5); capture(prefix+'_face')
adb('shell','input','keyevent','4'); time.sleep(1)
tap('Hand Music Studio'); time.sleep(1.5); capture(prefix+'_hand')
adb('shell','input','keyevent','4'); time.sleep(1)
tap('Create your melody'); time.sleep(1.5); capture(prefix+'_composer')
tap('Save'); time.sleep(1); capture(prefix+'_popup')
adb('shell','input','keyevent','4'); time.sleep(1)
tap('Settings'); time.sleep(1); capture(prefix+'_settings')
adb('shell','input','keyevent','4'); time.sleep(.7)
adb('shell','input','keyevent','4'); time.sleep(.7)
# This is only the unsaved QA composition just created above, never an owner row.
tap('Discard'); time.sleep(1)
print('Six previews complete; QA-only unsaved edit discarded; no saved data written.')
