add(sfx, pan(tone(784, .6, .04, ((1, 1), (2, .3)), 5), .2), .6); add(sfx, pan(tone(988, .6, .04, ((1, 1), (2, .3)), 5), .2), .9)  # dükkân kapısı
for k in range(3): add(sfx, pan(click(.6), 0), capT('BOŞ') + k*.15)                    # kasetçalar tuşları
n = int(1.4*SR); xs = np.arange(n)/SR; add(sfx, pan(bp(noise(n), 1500, 4500)*(.5+.5*np.sin(2*np.pi*9*xs)**2)*np.sin(np.pi*xs/1.4)*.1, .2), capT('KALEMLE'))  # bant sarma
for i, k in enumerate(('CD', 'İNTERNET', 'UYGULAMA')): add(sfx, pan(whoosh(.4), 0), capT(k) - .1, .5)
add(sfx, pan(lp(noise(int(.3*SR)), 400)*np.hanning(int(.3*SR))*.25, 0), capT('ARTIK YOK'))
