"""e-baumer/zscores @ c3462a5 -- B4: no restricted application of the LMS method beyond +-3 SD for
weight-for-age / -length / -height (WHO TR 2006 ch.7 pp.302-303). Values beyond +-3 differ by up to
~10 z and the WHO plausibility flags (WAZ < -6, |WHZ| > 5) exclude different children.
B5: no measurement-position argument / 0.7 cm standardisation (README only says "Length should be
used in place of height for children <= 2 years old").
B6 (LOW): any gender other than 1 is a girl (e.g. 'M', 2, None); zero/negative measurements give
finite z-scores.
Run: adapters/py-ebaumer-zscores/.venv/bin/python verification/py-ebaumer-zscores/repro_3.py
Source: https://github.com/e-baumer/zscores/blob/c3462a5e4d8bbc93b94ec3b75bc16b20ba7dc503/zscore_finder.py#L67-L82 ; #L172-L176
"""
from _common import zs, show
show("B4 boy 600 d (age=19), 5.2 kg  WFA", lambda: zs.z_score(gender=1, measure='wfa', weight=5.2, age=19), -5.987,
     "<- library < -6 => flagged implausible")
show("B5 boy 400 d (age=13), 71.6 cm STANDING  LFA", lambda: zs.z_score(gender=1, measure='lfa', length=71.6, age=13), -1.965,
     "<- no +0.7 cm: stunted vs not")
show("B6 gender='M', 70.5 cm, age=11  LFA", lambda: zs.z_score(gender='M', measure='lfa', length=70.5, age=11), "-2.129 (boy)",
     "<- silently scored as a girl")
show("B6 weight 0 kg, age=11  WFA", lambda: zs.z_score(gender=1, measure='wfa', weight=0.0, age=11), "NA")
