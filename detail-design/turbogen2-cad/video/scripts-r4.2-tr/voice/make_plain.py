# takes the raised name, the side watermark and the text about the name out of both videos
def ed(p,*R):
    m=open(p).read()
    for a,b,n in R:
        assert m.count(a)==n,(p,a,m.count(a));m=m.replace(a,b)
    open(p,'w').write(m)
skip="if(/shroud_name/.test(b.id))continue;"
ed('/home/user/video7/vid.js',("for(const b of d.bodies){","for(const b of d.bodies){"+skip,1),(";mark();",";",1))
ed('/home/user/mfg7/mfg.js',("for(const b of d.bodies){","for(const b of d.bodies){"+skip,1),(";mark();",";",1),("heat_shield shroud_name fire","heat_shield fire",1))
ed('/home/user/video7/data.js',('Kabartma isim, sıcak bölüm gömleğinin iki yanında ve üstündedir','Çelik gömlek ve yangın perdeleri, sıcak bölümü\\nöteki sistemlerden ayırır',1),
 ('[5.7, [690, -620, 130], [700, 0, 0], 34], [8.4, [640, -590, 150], [690, 0, 5], 34]','[5.7, [620, -1130, 290], [640, 0, -40], 36], [8.4, [430, -1130, 330], [600, 0, -40], 36]',1))
