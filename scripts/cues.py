# photo cues per section: (sentence, offset, image, motion, layout, kwargs)
def P(code, m='in', l='full', **kw): return (code, m, l, kw)
TOWN = {'B':'Bannack','G':'Garnet','E':'Elkhorn','Gr':'Granite','M':'Marysville','C':'Castle','X':'Intro'}
def path(code):
    pre=''.join(c for c in code if c.isalpha()); return f'{TOWN[pre]}/{code}.jpg'
# credit lines: code -> (name, source line or None). No entry = no SOURCE box.
WC='Wikimedia Commons'; MHS='Montana Historical Society Library and Archives'
CRED = {
 'B1':('Mark Holloway',WC),'B2':('Scott Akerman',WC),'B3':('Spend A Day Touring, LLC',WC),'B4':('Raymond Hitchcock',WC),'B5':('chippee',WC),'B6':('chippee',WC),
 'B7':('Mr Hicks46',WC),'B8':('Mark Holloway',WC),'B9':('Meanolduglyogre',WC),'B10':('Mark Holloway',WC),'B11':('Scott Harn',WC),
 'G1':('mypubliclands',WC),'G2':('John Manard',WC),'G3':('Seamus Murray',WC),'G4':('Sherb',WC),'G5':('Sherb',WC),'G6':('mypubliclands',WC),'G7':('mypubliclands',WC),'G8':('mypubliclands',WC),'G9':('mypubliclands',WC),
 'E1':('John N. DeHaas, Jr.',WC),'E2':('Bas van Oorschot',WC),'E3':('Montanabw',WC),'E4':('Montanabw',WC),'E5':('Mark Holloway',WC),'E6':('Montanabw',WC),'E7':(MHS,None),'E8':(MHS,None),'E9':(MHS,None),
 'Gr1':(MHS,None),'Gr3':('John Lloyd',WC),'Gr4':('Western Mining History',None),'Gr5':('Western Mining History',None),
 'M1':('Frank Jay Haynes',WC),'M2':('Beinecke Library',WC),'M3':('Carleton Watkins',WC),'M4':('Tech. Sgt. Chad Thompson','Malmstrom Air Force Base'),'M5':('Terry Dunlap','Highways-Byways'),
 'C1':('Montana State University Library',None),'C2':('Montana State University Library',None),'C3':('Montana State University Library',None),'C4':('Montana State University Library',None),
}
Z = {}
Z[0] = dict(shots=[
 (0,0,P('B9','in')),(1,0,P('B7','in')),(2,0,P('B10','out')),(3,0,P('X2','in')),(4,0,P('G8','in',l='card',scale=1.05)),
 (5,0,P('E1','in',l='card',scale=1.1)),(6,0,P('Gr1','up')),(7,0,P('M3','in')),(8,0,P('C12','in')),(9,0,P('X11','in')),(10,0,P('X5','out'))],
 ovs=[(0,0.3,None,'stamp',dict(text='JULY 28, 1862 · GOLD')),(1,0.2,None,'stamp',dict(text='1864 · TERRITORIAL CAPITAL')),(2,0.2,None,'slam',dict(text='THE GOVERNMENT LEFT',size=130)),
      (4,0.2,None,'slam',dict(text='A SALOON FIRE',size=150)),(5,0.2,None,'slam',dict(text='LOST ITS CHILDREN',size=150)),(6,0.2,None,'slam',dict(text='A WHISTLE',size=150)),
      (7,0.2,None,'slam',dict(text='RICH OVERNIGHT',size=150)),(8,0.2,None,'slam',dict(text='PRIVATE LAND',size=150)),(10,0,None,'slam',dict(text='WHEN THE GOLD RUNS OUT',pos='c',size=120))],
 sfx=[(2,0.2,'hit'),(4,0.2,'hit'),(5,0.2,'hit'),(6,0.2,'hit'),(7,0.2,'hit'),(8,0.2,'hit'),(10,0,'sub'),(10,0.3,'riser:7')],
 cut=False)
Z[1] = dict(shots=[
 (0,0.0,P('B3','in',fw=0.9)),(1,0,P('B9','in')),(2,0,P('B9','r',fw=.62,cx=.3,cy=.55)),(3,0,P('B11','in')),(4,0,P('B3','out')),(5,0,P('B7','in')),
 (6,0,P('B8','in')),(7,0,P('B6','in',l='card',scale=1.05)),(8,0,P('B10','in')),(9,0,P('B11','out',fw=.8)),(10,0,P('B5','r')),(11,0,P('B9','out',fw=.85,cx=.3,cy=.6)),
 (12,0,P('B4','in',l='card',scale=1.05)),(13,0,P('B1','in',l='card',scale=1.05)),(14,0,P('B2','in'))],
 ovs=[(1,0.3,None,'stamp',dict(text='JULY 28, 1862 · JOHN WHITE')),(5,0.3,None,'counter',dict(frm=0,to=3000,label='People · 1863, and more')),(7,0.3,None,'stamp',dict(text='1864 · FIRST TERRITORIAL CAPITAL')),
      (9,0.3,None,'stamp',dict(text='1865 · CAPITAL MOVES TO VIRGINIA CITY')),(11,0.3,None,'stamp',dict(text='1970s · LAST RESIDENTS LEAVE')),(13,0.3,None,'stamp',dict(text='50+ BUILDINGS STILL STANDING'))],
 sfx=[(14,0.3,'hit')])
Z[2] = dict(shots=[
 (0,0,P('G2','in')),(1,0,P('G9','in')),(2,0,P('G6','in',l='card',scale=1.08)),(3,0,P('G7','in')),(4,0,P('G7','r',fw=.55,cx=.72,cy=.5)),(5,0,P('G8','in',l='card',scale=1.08)),
 (6,0,P('G4','in')),(7,0,P('G3','in',fw=.85)),(8,0,P('G9','r')),(9,0,P('G6','out',l='card',scale=1.08)),(10,0,P('G8','in',fw=.85)),(11,0,P('G7','out',fw=.5,cx=.6,cy=.55)),
 (12,0,P('G1','in')),(13,0,P('G5','in')),(14,0,P('G3','out')),(15,0,P('G4','r',fw=.9)),(16,0,P('G2','out'))],
 ovs=[(3,0.3,None,'counter',dict(frm=0,to=1000,label='People · by some accounts')),(5,0.3,None,'stamp',dict(text='1896 · POST OFFICE')),(8,0.3,None,'counter',dict(frm=0,to=300000,label='Gold · Nancy Hanks Mine',prefix='$')),
      (9,0.3,None,'counter',dict(frm=1000,to=150,label='People · by 1905')),(10,0.3,None,'stamp',dict(text='OCT 4, 1912 · FIRE')),(12,0.3,None,'stamp',dict(text='1934 · GOLD PRICE RISES')),(14,0.3,None,'stamp',dict(text='1940s · GHOST TOWN'))],
 sfx=[(10,0.2,'hit'),(16,0.3,'hit')])
Z[3] = dict(shots=[
 (0,0,P('E6','in')),(1,0,P('E5','in')),(2,0,P('E7','in',l='card',scale=1.08)),(3,0,P('E9','in')),(4,0,P('E4','in')),(5,0,P('E7','r',l='card',scale=1.08)),
 (6,0,P('E1','in',l='card',scale=1.1)),(7,0,P('E3','in')),(8,0,P('E2','in')),(9,0,P('E2','r',fw=.65,cx=.4,cy=.55)),(10,0,P('E1','out',l='card',scale=1.1)),(11,0,P('E8','in')),
 (12,0,P('E9','out')),(13,0,P('E4','out')),(14,0,P('E2','out',fw=.85)),(15,0,P('E6','out'))],
 ovs=[(1,0.3,None,'stamp',dict(text='1868 · SILVER FOUND')),(2,0.3,None,'stamp',dict(text='1872 · FOUNDED')),(3,0.3,None,'counter',dict(frm=0,to=14,label='Silver · Elkhorn Mine',prefix='$',suffix=' MILLION')),
      (6,0.3,None,'stamp',dict(text='WINTER 1889–90 · DIPHTHERIA')),(8,0.3,None,'stamp',dict(text='1893 · FRATERNITY HALL')),(12,0.3,None,'stamp',dict(text='1930s · MINES CLOSE')),(14,0.2,None,'slam',dict(text='MONTANA’S SMALLEST STATE PARK',size=84))],
 sfx=[(14,0.2,'hit'),(15,0.3,'hit')])
Z[4] = dict(shots=[
 (0,0,P('Gr4','in',fw=.9,cy=.45)),(1,0,P('Gr2','in')),(2,0,P('Gr8','in')),(3,0,P('Gr4','r',fw=.75,cx=.7,cy=.4)),(4,0,P('Gr2','r',fw=.6,cx=.4,cy=.55)),(5,0,P('Gr4','out',fw=.55,cx=.55,cy=.55)),
 (6,0,P('Gr3','in')),(7,0,P('Gr2','in',fw=.8)),(8,0,P('Gr1','in')),(9,0,P('Gr5','in',fw=.9)),(10,0,P('Gr1','r',fw=.7,cx=.6,cy=.5)),(11,0,P('Gr1','up',fw=.5,cx=.3,cy=.3)),
 (12,0,P('Gr4','out')),(13,0,P('Gr7','in')),(14,0,P('Gr6','in')),(15,0,P('Gr8','out'))],
 ovs=[(1,0.3,None,'stamp',dict(text='1865 · HECTOR HORTON')),(2,0.3,None,'stamp',dict(text='1872 · HOLLAND')),(3,0.3,None,'stamp',dict(text='1884 · COMPANY TOWN')),(4,0.3,None,'stamp',dict(text='$2.50 A MONTH · LOT RENT')),
      (5,0.3,None,'counter',dict(frm=0,to=18,label='Saloons')),(6,0.3,None,'stamp',dict(text='1890 · MINERS’ UNION HALL')),(7,0.3,None,'counter',dict(frm=0,to=3000,label='People · and more')),
      (8,0.3,None,'stamp',dict(text='1890 · ABOUT $4 MILLION')),(9,0.2,None,'slam',dict(text='THE SILVER PANIC OF 1893',size=100)),(12,0.3,None,'counter',dict(frm=3000,to=140,label='People · a year later'))],
 sfx=[(9,0.2,'hit'),(15,0.3,'hit')])
Z[5] = dict(shots=[
 (0,0,P('M2','in')),(1,0,P('M2','r',fw=.6,cx=.4,cy=.55)),(2,0,P('M1','in',l='card',scale=1.08)),(3,0,P('M3','in')),(4,0,P('M3','in',fw=.5,cx=.3,cy=.6)),(5,0,P('M1','r',fw=.6,cx=.4,cy=.55)),
 (6,0,P('M2','out')),(7,0,P('M3','out')),(8,0,P('M1','out',l='card',scale=1.08)),(9,0,P('M2','in',fw=.6,cx=.5,cy=.65)),(10,0,P('M2','l',fw=.8,cx=.7,cy=.5)),(11,0,P('M4','in')),
 (12,0,P('M4','r',fw=.8,cx=.4,cy=.55)),(13,0,P('M5','in')),(14,0,P('M5','out'))],
 ovs=[(3,0.3,None,'stamp',dict(text='1876 · THE DRUMLUMMON')),(6,0.3,None,'stamp',dict(text='ABOUT $1.5 MILLION · SOLD')),(8,0.3,None,'counter',dict(frm=0,to=3000,label='People · low estimate')),
      (9,0.3,None,'stamp',dict(text='BY 1900 · TENS OF MILLIONS')),(12,0.3,None,'counter',dict(frm=3000,to=82,label='People · 2020 census'))],
 sfx=[(14,0.3,'hit')])
Z[6] = dict(shots=[
 (0,0,P('C9','in')),(1,0,P('C4','in',l='card',scale=1.05)),(2,0,P('C3','in',l='card',scale=1.05)),(3,0,P('C7','in')),(4,0,P('C1','in',l='card',scale=1.08)),(5,0,P('C8','in')),
 (6,0,P('C8','l',fw=.5,cx=.8,cy=.45)),(7,0,P('C2','in',l='card',scale=1.05)),(8,0,P('C10','in')),(9,0,P('C9','out')),(10,0,P('C3','out',l='card',scale=1.05)),(11,0,P('C10','r',fw=.7,cx=.6,cy=.55)),
 (12,0,P('C12','in')),(13,0,P('C12','r',fw=.7,cx=.7,cy=.6)),(14,0,P('C11','in',l='card',scale=1.05))],
 ovs=[(1,0.3,None,'stamp',dict(text='1882 · HANSON BARNES')),(3,0.3,None,'counter',dict(frm=0,to=991,label='Claims · within seven years')),(4,0.3,None,'stamp',dict(text='APR 20, 1887 · FIRST SMELTER')),
      (5,0.3,None,'counter',dict(frm=0,to=2000,label='People · about')),(7,0.2,None,'slam',dict(text='SILVER PANIC OF 1893',size=110)),(11,0.3,None,'stamp',dict(text='1950 · CUMBERLAND MINE CLOSES')),(12,0.3,None,'stamp',dict(text='PRIVATE LAND'))],
 sfx=[(7,0.2,'hit'),(14,0.3,'hit')])
Z[7] = dict(shots=[
 (0,0,P('X13','in')),(1,0,P('G8','in',fw=.9)),(2,0,P('E1','in',l='card',scale=1.1)),(3,0,P('Gr1','in')),(4,0,P('M3','in')),(5,0,P('C12','in')),(6,0,P('X7','in'))],
 ovs=[],sfx=[(0,0.3,'sub')],cut=False)
