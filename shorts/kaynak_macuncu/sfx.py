for k in range(14): add(sfx, pan(tone(1200, .09, .05, ((1, 1), (3, .3))), 0), .4 + k*.11)   # okul zili
for k in range(12): add(sfx, pan(nz(.12, 800, 3000, .08, 20), .2), capT('ÇEVİRİR') + k*.2)    # çubuk sarma
add(sfx, pan(tone(660, .5, .05, ((1, 1), (2, .3)), 6), 0), capT('KARARIYDI') + .3)          # düşünme "tın"
for k in range(4): add(sfx, pan(nz(.15, 300, 1500, .12, 25), (-1)**k*.3), capT('YAPIŞ') + k*.25)  # yapış
for k in range(6): add(sfx, pan(tone(523*2**(k/6), .25, .03, ((1, 1),), 8), .2), capT('BAYRAM') + k*.3)  # panayır tınısı
