"""Revise only the explanatory Figure6 annotation; saved numerical fields unchanged."""
from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent;old=D.parent/'18_manuscript_development'
src=(old/'make_figures.py').read_text(encoding='utf-8')
header=src[:src.index('# 1. Actual measured front')]
body=src[src.index('# 6. Historical template-domain'):src.index("if '--repair16' in sys.argv:print('FIGURES1_AND6_LAYOUT_REPAIRED')")]
script=header+body
script=script.replace("OUT=D/'publication_figures'","OUT=D/'Publication_Quality_Figures'")
script=script.replace("f'Figure_{num}_{name}","f'Figure_{num:02d}_{name}")
script=script.replace('0.60 mm amendment:\\n3 unsupported queries;\\nbranch terminated.','0.60 mm domain:\\n3 unsupported queries;\\nincomplete support.')
assert 'branch terminated.' not in script
(D/'resolved_figure6_builder.py').write_text(script,encoding='utf-8')
exec(compile(script,str(D/'resolved_figure6_builder.py'),'exec'),{'__name__':'__main__','__file__':str(D/'resolved_figure6_builder.py')})
p=D/'Publication_Quality_Figures/FIGURE_INDEX.json';q=json.loads(p.read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for x in q['figures']:
 if x['number']==6:x.update(PNG_SHA256=sha(D/'Publication_Quality_Figures'/(x['stem']+'.png')),revision='Explanatory annotation only: incomplete response support, no project stopping terminology; same saved fields and axes')
p.write_text(json.dumps(q,ensure_ascii=False,indent=2),encoding='utf-8')
print('FIGURE6_ANNOTATION_REVISED_WITH_UNCHANGED_SAVED_FIELDS')
