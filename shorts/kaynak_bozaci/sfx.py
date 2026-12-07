n = int((scenes[1] + 2)*SR); xs = np.arange(n)/SR; add(sfx, np.stack([lp(noise(n), 500)*.03, lp(noise(n), 500)*.03], 1), 0)   # kış rüzgârı
add(sfx, pan(tone(1500, .3, .03, ((1, 1), (2, .4)), 8), -.3), capT('SEPET'))      # pencere
for k in range(3): add(sfx, pan(nz(.35, 300, 1800, .08, 6), .2), capT('BARDAK') + k*.4)   # dökülme
for k in range(10): add(sfx, pan(nz(.03, 2000, 8000, .12, 90), rng.uniform(-.5, .5)), capT('LEBLEBİ') + k*.06)  # leblebi
n = int(2.5*SR); xs = np.arange(n)/SR; add(sfx, pan(lp(noise(n), 700)*.05*np.sin(np.pi*xs/2.5), 0), capT('ŞEHİRLER'))  # şehir uğultusu
