"""Build the illustrated Record Clocks study with ReportLab. See REPRODUCE.md."""

from pathlib import Path
from math import hypot
from os import environ
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

output = Path(__file__).resolve().parents[1] / 'Can records make a clock.pdf'
fonts = Path(environ.get('RECORD_CLOCKS_FONT_DIR', 'C:/Windows/Fonts'))
for name,font in [('R','calibri.ttf'),('B','calibrib.ttf'),('I','calibrii.ttf'),('BI','calibriz.ttf'),
                  ('H','georgia.ttf'),('HI','georgiai.ttf'),('HB','georgiab.ttf'),('M','cambria.ttc')]:
    pdfmetrics.registerFont(TTFont(name,str(fonts / font)))
pdfmetrics.registerFontFamily('R', normal='R', bold='B', italic='I', boldItalic='BI')
pdfmetrics.registerFontFamily('H', normal='H', bold='HB', italic='HI', boldItalic='HI')
W,H=A4
L=46
w=W-2*L
ink='#172F40'
muted='#465C69'
peacock='#006A68'
warm='#A3482C'
gold='#D58550'
bg='#FFFDF9'
mint='#E6F3EF'
sand='#FAEDE3'
rule='#D2DCD9'
blue='#ECF1F4'
c=canvas.Canvas(str(output),pagesize=A4,pageCompression=1, invariant=1)
c.setTitle('Can records make a clock?')
c.setAuthor('Mathilde · Record Clocks')
c.setSubject('Time, distance and record order. Conditional results, counterexamples and a simulation.')
num=0
y=0
def fill(color): c.setFillColor(HexColor(color))
def rect(x,t,ww,h,color,r=0):
    fill(color)
    c.roundRect(x,H-t-h,ww,h,r,fill=1,stroke=0)
def txt(x,t,s,font='R',size=13,color=ink,align='left'):
    c.setFont(font,size)
    fill(color)
    length=pdfmetrics.stringWidth(s,font,size)
    x0=x-({'left':0,'center':.5,'right':1}[align])*length
    if x0<8 or x0+length>W-8: print('EDGE',num,s)
    c.drawString(x0,H-t,s)
def line(a,t,b,u,color=rule,width=1,dash=False):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(width)
    if dash: c.setDash(3,3)
    c.line(a,H-t,b,H-u)
    if dash: c.setDash()
def circle(x,t,r,color):
    fill(color)
    c.circle(x,H-t,r,stroke=0,fill=1)
def arrow(x,t,xx,tt,color=ink):
    length=hypot(tt-t,xx-x)
    dx,dy=(xx-x)/length,(tt-t)/length
    endx,endy=xx-9*dx,tt-9*dy
    line(x+9*dx,t+9*dy,endx,endy,color,1.3)
    for sign in (-1,1):
        line(endx,endy,endx-7*dx+sign*3.3*dy,endy-7*dy-sign*3.3*dx,color,1.3)
def wrap(s,x,t,width,size=13.7,leading=None,font='R',color=ink,draw=True):
    sty=ParagraphStyle('copy',fontName=font,textColor=HexColor(color),fontSize=size,leading=leading or size*1.35,
                       spaceAfter=0,spaceBefore=0,splitLongWords=False)
    pp=Paragraph(s,sty)
    _,height=pp.wrap(width,1000)
    if draw: pp.drawOn(c,x,H-t-height)
    return height
def P(s,size=None,pad=None):
    global y
    y+=wrap(s,L,y,w,size or base)+ (pad if pad is not None else 10)
def cap(s):
    global y
    y+=wrap(s,L,y,w,11.3,14.4,'I',muted)+10
def title(s):
    global y
    y+=6
    txt(L,y+14,s,'B',16.6,peacock)
    y+=23
def call(label,s,accent=False):
    global y
    size=base-.25
    height=wrap(s,L+15,y+31,w-30,size,draw=False)+43
    rect(L,y,w,height,sand if accent else mint,7)
    txt(L+15,y+20,label,'B',13.5,warm if accent else peacock)
    wrap(s,L+15,y+28,w-30,size)
    y+=height+11
def eq(s,size=19,back=blue):
    global y
    size=min(size,(w-30)/pdfmetrics.stringWidth(s,'M',1))
    rect(L,y,w,size+27,back,6)
    txt(W/2,y+size+7,s,'M',size,ink,'center')
    y+=size+38
def table(headers,rows,widths,size=12.3,hh=28,align=None):
    global y
    assert abs(sum(widths)-1)<.01
    for i,row in enumerate([headers]+rows):
        rect(L,y,w,hh,ink if not i else (mint if i%2 else blue))
        xx=L
        for j,(cell,fraction) in enumerate(zip(row,widths)):
            wd=w*fraction
            font='B' if not i or j==0 else 'R'
            side=align[j] if align else ('left' if j==0 else 'center')
            x=xx+(9 if side=='left' else (wd-9 if side=='right' else wd/2))
            scale=min(size,(wd-15)/pdfmetrics.stringWidth(str(cell),font,1))
            if scale < size-.6: print('scale',num,cell,round(scale,1))
            txt(x,y+hh/2+scale*.32,str(cell),font,scale,bg if not i else ink,side)
            xx+=wd
        y+=hh
    y+=11
def end():
    print('page',num,'bottom',round(y), 'room',round(787-y))
    line(L,H-45,W-L,H-45)
    txt(L,H-25,'RECORDS   /   CLOCKS   /   GEOMETRY','B',9.4,muted)
    txt(W-L,H-25,str(num).zfill(2),'B',10.8,muted,'right')
    c.showPage()
def start(section,head,lead=None,small=False):
    global y,num,base
    if num: end()
    num+=1
    base=12.6 if small else 13.8
    c.bookmarkPage('page'+str(num))
    c.addOutlineEntry(head,'page'+str(num),0)
    rect(0,0,W,H,bg)
    txt(L,39,section.upper(),'B',10.2,peacock)
    txt(W-L,39,'18 DECEMBER 2026','B',10.1,muted,'right')
    line(L,49,W-L,49,rule,1)
    size=min(28,w/pdfmetrics.stringWidth(head,'H',1))
    txt(L,87,head,'H',size)
    y=104
    if lead:
        y+=wrap(lead,L,y,w,15.2,20.2,'HI',peacock)+16
def echo(n):
    global y
    rect(L,y,w,159,blue,8)
    x=lambda i:L+30+(w-60)*(i/16)
    for t,count,col in [(y+47,16,peacock),(y+119,n,warm)]:
        line(x(0),t,x(count),t,col,1)
        for i in range(count+1): circle(x(i),t,2.1,col)
    for i in [0,4,10,16]:
        txt(x(i),y+23,'A '+str(i),'B',12,peacock,'center')
        circle(x(i),y+47,5 if i!=10 else 3.5,peacock)
    txt(x(10),y+37,'midpoint','R',9.5,muted,'center')
    for i in [0,n]:
        txt(x(i),y+144,'B '+str(i),'B',12,warm,'center')
        rect(x(i)-4.5,y+114.5,9,9,warm,1)
    arrow(x(4),y+47,x(n),y+119)
    arrow(x(n),y+119,x(16),y+47)
    y+=168

start('Record Clocks   /   First study','Can records make a clock?',
      'Imagine that everything about a life already exists. What could someone inside that life discover by comparing memories?')
P('Spread four cards across a table. Every card shows a lamp glowing exactly the same red. Under the lamp, each card shows the impressions its observer carries.')
def redcards():
    global y
    gap=8
    width=(w-3*gap)/4
    for i,k in enumerate([3,1,4,2]):
        x=L+i*(width+gap)
        cx=x+width/2
        rect(x,y,width,120,blue,7)
        circle(cx,y+38,25,'#F5D7D1')
        circle(cx,y+38,16,'#BB3739')
        for q in range(k):
            rect(cx+(q-(k-1)/2)*15-5,y+78,10,10,'#BB3739',2)
        txt(cx,y+108,str(k)+' retained '+('mark' if k==1 else 'marks'),'B',11.5,ink,'center')
    y+=132
redcards()
P('You can put them in order even though I shuffled them. Each longer record contains the shorter one. We can read a direction from that relationship while all four cards lie perfectly still.')
P('With the cards in order, a journey from the first to the fourth can take three hops. The observer can also skip straight to the fourth scene in one hop. To make both routes possible, we have to say what the scene includes. If each landing writes one mark, the two arriving observers carry different records.')
call('The question that decides the outcome','If an observer takes twice as many steps through the same story, must an ideal physical clock count twice as much time? The freedom to skip leaves this open.')
title('What we can derive')
P('Two observers who keep sufficiently regular, reciprocal records can recover the familiar relativity equation without starting with metres, seconds or a map. The same premise of a fixed reality also admits counterexamples. We can identify the extra rules by changing them one at a time.')
cap('Pages 2–5 walk through the arithmetic. Pages 6–10 explore how the clocks could arise. The final pages give proofs, checks and sources. No calculus is needed for the walkthrough.')

start('The experiment   /   1','An echo on paper',
      'A record can contain a trace of another record. We can compare two histories using only those traces.')
P('Give Alice and Bea a common starting entry numbered zero. Each numbers her own hops. Imagine the completed histories lying open in front of you. Alice’s fourth entry has a tiny identifying mark, like a pressed flower.')
echo(8)
cap('Each row has its own numbering. The arrows mean “first appears here”. Their angles and lengths have no physical significance.')
P('<b>Alice 4.</b> Here is the original flower. Call this entry number <b>p</b> for the first mark.')
P('<b>Bea 8.</b> This is the first entry in Bea’s history that contains a trace of Alice’s fourth. Bea’s entry has its own identifying detail. Call its number <b>n</b>.')
P('<b>Alice 16.</b> This is the first entry in Alice’s history that includes a trace of that particular entry of Bea’s. Call its number <b>q</b>.')
title('Which facts have we added?')
P('The original proposal gives us individual paths and accumulated histories. For the experiment we give the observers a common origin, reliable cross-references, and a way to identify first appearances. The returning trace identifies Bea’s encounter itself, with no extra waiting step.')
call('What Alice could know','Alice learns where to place the encounter retrospectively, once she has entry 16. The number 10 on her row is a midpoint she can calculate. She need not have known at entry 10 what Bea was seeing.')

start('The experiment   /   2','Where the minus sign comes from',
      'The crucial prediction is the middle number. Hide Bea’s page. Can Alice tell which entry carries her flower?')
P('Try two rules. <b>Steadiness</b> means doubling the original entry number doubles the first appearance number, and similarly for any whole multiple. <b>Reciprocity</b> means swapping books gives the same conversion.')
P('Suppose the first tag from each book appears at entry 2 of the other. The rules predict that 4 goes to 8, and 8 goes to 16. Even without knowing the multiplier, equal ratios tell us this much.')
eq('n / p = q / n      →      n² = p × q      →      n² = 4 × 16 = 64')
P('The missing entry is 8. It is the <b>geometric mean</b> of 4 and 16, the number equally far from both in terms of multiplication. In terms of addition, the middle is 10.')
title('Give the two outer numbers familiar names')
P('Call the midpoint Alice’s assigned time <b>T</b>. Half the gap measures separation <b>X</b> in her hops. These are symmetric radar conventions. For 4 and 16 we get T = 10 and X = 6.')
eq('p = T − X             q = T + X')
P('Multiply. The two middle terms cancel. That is why a minus sign appears.')
eq('n² = (T − X)(T + X) = T² − X² = 10² − 6² = 64',18,mint)
P('Write <b>D = C X</b> to express separation in distance units. C converts hops to distance. Identifying it with the physical speed of light requires evidence.')
eq('N(observer)²  =  N(reference)²  −  (D/C)²',17,sand)
cap('Here n counts Bea’s hops from zero. The reference number is T, Alice’s midpoint from zero. She actually reads q when the echo arrives.')

start('The experiment   /   3','Three possible worlds',
      'Keep Alice’s two entry numbers fixed. Change the way the two histories fit together.')
table(['Rule for first appearances','Alice','Bea','Alice again','n²'],[
    ['Double in either direction',4,8,16,64],['Fourfold out, unchanged back',4,16,16,256],
    ['Same rule, changing multiplier',4,10,16,100]],[.44,.115,.115,.22,.11])
P('Each world contains fixed records that can be put in a consistent order. Alice assigns the encounter a time of 10 and a separation of 6 in all three worlds. Only one gives Bea a count whose square equals 64.')
title('What happens when resolution doubles?')
P('Start with the first world. Give Bea two internal entries for every old entry. Keep the flower and its returning trace at Alice 4 and Alice 16. Bea’s old entry 8 now has number 16. A richer history fits between the same two public marks.')
P('If both observers know that Bea makes two entries per standard tick, dividing her count by two restores agreement. If she changes her resolution unpredictably, there may be no single conversion factor.')
title('Even symmetry on its own leaves room')
P('In the third world both books use this exact rule. Add twice the incoming number, but cap the amount you add at six. Starting with 4, add 6 to reach 10. Starting with 10, add 6 to reach 16. The books agree about the rule, yet the conversion ratio changes.')
call('What the counterexample establishes','No single function of Alice’s two numbers can recover every freely chosen hop count. The conflict persists even if you know her entire list of send-and-return numbers in the first two worlds. Both give Alice the same fourfold round trip.',True)
cap('In the second world Bea’s extra entries may have their own distinct content. Alice can detect the difference if Bea also communicates her local entry number.')

start('The experiment   /   4','A clock can be too exact',
      'A law can fit whole groups of hops beautifully and still struggle to fit each individual hop.')
P('Suppose both directions use the same increasing rule. Every positive mark appears at a strictly larger index in the other book. Demand the exact equation at every single starting entry, including the very first.')
P('Then the whole rule is determined by the fate of entry 1. If 1 maps to 2, the entire book must double. If 1 maps to 3, the entire book must triple. This follows even if steadiness is never assumed separately. The proof appears on page 11.')
table(['First appearance rule','Echo for one start','Separation / time'],[
    ['Same index (rest limit)','1 → 1 → 1','0'],
    ['Double','1 → 2 → 4','3/5 = 0.60'],
    ['Triple','1 → 3 → 9','8/10 = 0.80'],
    ['Quadruple','1 → 4 → 16','15/17 ≈ 0.88']],[.415,.31,.275],12.6)
P('The smallest positive speed fraction in this strict model would be 0.60. That implausibly large jump comes from demanding exactness at every indivisible mark. The rest case identifies simultaneous marks or uses a zero-separation limit.')
title('Use a longer stretch of the book')
P('Match every ten entries to eleven in the other book. At shared block boundaries we now have 100 → 110 → 121. The midpoint is 110.5 and the half-gap is 10.5, giving a speed fraction of about 0.095. At intermediate entries a first appearance can round up to a whole hop.')
call('The distinction worth keeping','An ideal clock may agree with the equation over long stretches while its microscopic steps are discrete. More intermediate impressions can also change the richness of an experience independently of any clock reading.')
cap('Here speed fraction means X/T for a steady comparison from a common origin. A universal physical signal speed remains an additional interpretation.')

start('Building a clock   /   1','Two catalogues of the same world',
      'Could the regularity of an ideal clock itself come from the way a fixed collection of records is organised?')
P('Two catalogues list five cards in different orders. An observer can hop from one card to another whenever <b>both catalogues agree</b> that the second is further down the list. Nobody needs to turn a page.')
def catalogues():
    global y
    rect(L,y,w,148,blue,7)
    a='ABCDE'
    b='CABED'
    x=lambda i:L+115+i*82
    for j in [2,3,0,1,4]:
        char=a[j]
        wanted=char in 'ABE'
        line(x(j),y+46,x(b.index(char)),y+102,peacock if wanted else '#A8B5BD',1.8 if wanted else 1,wanted==False)
    for t,chars,name in [(y+34,a,'First'),(y+114,b,'Second')]:
        txt(L+15,t+4,name,'B',13)
        for j,char in enumerate(chars):
            active=char in 'ABE'
            circle(x(j),t,15,peacock if active else bg)
            txt(x(j),t+5,char,'B',15,bg if active else muted,'center')
    y+=156
catalogues()
P('Trace A, B and E in both rows. Their order agrees, so A → B → E works. A → E also works. Try to fit C between A and B. One catalogue puts it before A, and the other puts it after B. There is no place for C in that particular history.')
P('The longest history here uses three cards. Start at a common blank entry, so that visiting the first card counts as one hop. The longest count measures how many successive distinctions <b>could</b> have been made. An observer can take fewer.')
title('A second hypothesis about clocks')
P('Use the greatest available hop count between two fixed markers as an ideal inertial clock. You can compute it locally on the graph of records. Give each card a score one greater than the largest score among cards that could precede it. A card with no predecessor scores one.')
call('Why choose the longest history?','It gives a reproducible question about the fixed world. It is an extra clock rule. We still have to explain why an actual clock would track it, and why an observer might sometimes skip available steps.')
cap('In mathematics this is a longest chain in a partial order. Several equally long histories can give the same reading.')

start('Building a clock   /   2','How the square root arises',
      'Give each catalogue sixteen sections. Scatter the cards independently and uniformly through the sections of each book, then shuffle within sections.')
P('Keep only cards that fall inside both selected ranges. A little square below is one possible pair of section numbers. Each pair is equally likely. The drawing is a way of counting possibilities.')
def grid():
    global y
    for j,(p,q,col) in enumerate([(16,4,warm),(8,8,peacock),(10,10,ink)]):
        cx=L+w*(j+.5)/3
        cell=7.55
        for a in range(16):
            for b in range(16):
                rect(cx-8*cell+a*cell,y+(15-b)*cell,cell-1,cell-1,col if a<p and b<q else '#E1E7E8',.8)
        txt(cx,y+141,f'{p} × {q} = {p*q}','B',13.5,col,'center')
    y+=154
grid()
P('The first and second windows each admit 64 of the 256 possible pairs. They contain the same <b>distribution</b> of card counts. Given the count, the two relative orders inside either window are just two random shuffles. The entire distribution of longest histories therefore agrees, even in a small world.')
P('The side of the matching square is the square root of the number of admitted pairs. The 16-by-4 window behaves like an 8-by-8 square. The balanced window at the same arithmetic midpoint is 10 by 10.')
title('Why would side length count hops?')
P('Put smaller squares end to end along the diagonal. Every selected card in the first square can precede every card in the next. Long histories join up. In a dense, uniformly scattered world the maximum count grows in proportion to the side of a square. Page 13 proves the scaling.')
eq('Count ratio at high density     →     8 / 10 = 0.8',17,mint)
cap('The 8 and 10 are section lengths. Actual hop counts fluctuate and depend on the density. A common conversion cancels when we compare the two. Two independent orders are a strong assumption about structure.')

start('Building a clock   /   3','Where could three directions hide?',
      'One possibility begins with two input channels and keeps track of how their readings overlap.')
P('Record the strength of each signal and two measures of how they line up. Compare them directly, then with one signal shifted by a quarter-turn of phase. A phase is an internal angle, as on a dial.')
table(['Stored information','What we can calculate'],[
    ['Two strengths, u and v','Their average T and imbalance Z'],
    ['Two components of overlap','Two more contrasts, X and Y']],[.43,.57],12.9,30,['left','left'])
P('Join two summaries if you can get from the first to the second by appending readings. A new batch can only add strength to any mixture of the channels. This limits the size of its overlap.')
eq('X² + Y²  ≤  u × v',20)
P('For a batch of new readings, u and v are its added strengths. Their average is T and their half-difference is Z. This means u = T + Z and v = T − Z. Substituting gives a familiar constraint.')
eq('X² + Y² + Z²  ≤  T²',20,mint)
P('There are three independently adjustable contrasts. Their combined size behaves like ordinary three-dimensional distance, and the average bounds it. The longest-history rule gives the corresponding clock reading in a dense uniform model.')
call('What supplied the three?','Two simple totals leave one contrast. A single real overlap adds a second. Two overlap components give three. Explaining why nature would use this particular kind of channel is a further question.',True)
cap('The combined size of the three contrasts plays the role of the single gap on page 3.')

start('Numerical experiment','What happened when we counted?',
      'We generated fixed worlds, found the longest histories and let one observer take every other step.')
P('The two models use the same test case as Alice and Bea. The limiting prediction is 0.8 for Bea’s count divided by Alice’s assigned time. The table shows ratios of averages across separately generated worlds. The last column changes only Bea’s choice of stops.')
table(['Model','Mean records','Worlds','Full count','Skipping'],[
    ['Two lists','256','2,000','0.802','0.415'],
    ['Two lists','4,096','500','0.803','0.405'],
    ['Two lists','65,536','200','0.803','0.402'],
    ['Two lists','1,048,576','20','0.804','0.402'],
    ['Two channels','256','2,000','0.783','0.456'],
    ['Two channels','4,096','500','0.802','0.432'],
    ['Two channels','65,536','100','0.808','0.417']],[.25,.215,.16,.19,.185],12.5,26)
title('Averages can hide how much each clock wanders')
P('For each world we checked how far the squared clock count lies from the prediction, divided by the square of Alice’s midpoint. Smaller means better agreement. Taking an absolute value prevents opposite mistakes from cancelling.')
def graph():
    global y
    rect(L,y,w,145,blue,7)
    xs=[L+117,L+267,L+417]
    for j,x in enumerate(xs):
        line(x,y+21,x,y+107,rule)
        txt(x,y+132,('256','4,096','65,536')[j],'B',11.4,muted,'center')
    for s,values,col in [('Two channels',[.25418,.14464,.08487],warm),('Two lists',[.15847,.06639,.02476],peacock)]:
        ys=[y+106-v*304 for v in values]
        txt(xs[0]-12,ys[0]+4,s,'B',11.4,col,'right')
        for d in range(2): line(xs[d],ys[d],xs[d+1],ys[d+1],col,1.8)
        for x,t,n in zip(xs,ys,values):
            circle(x,t,3.8,col)
            txt(x+10,t-2,f'{n:.3f}','B',11.2,col)
    y+=155
graph()
cap('Mean absolute discrepancy against mean number of records, on three equally spaced size steps of ×16. The denser worlds tend to give the equation more closely. Simulation details and uncertainty appear on page 14.')
P('These tests check mathematical models we chose. To learn about nature, we would need an independent way to identify its records and measure their counts.',pad=0)

start('Back to the original question','What could prove us wrong?',
      'Suppose someone objects that any disagreement can be explained away by saying each observer has a different resolution. How could we test that explanation?')
P('Bring in a third observer, Cleo. Assume one fixed resolution per observer. For each pair, measure how the numbers of first appearances scale in the two directions. Divide one multiplier by the reverse multiplier. Call the result the pair’s ratio.')
def three():
    global y
    rect(L,y,w,137,blue,7)
    x1,x2,x3=L+39,L+172,L+106
    y1,y2=y+104,y+29
    for a,b,d,e in [(x1,y1,x3,y2),(x3,y2,x2,y1),(x2,y1,x1,y1)]: arrow(a,b,d,e,peacock)
    for x,t,letter in [(x1,y1,'A'),(x3,y2,'B'),(x2,y1,'C')]:
        circle(x,t,13,peacock)
        txt(x,t+4,letter,'B',12.6,bg,'center')
    txt(x1+11,y+56,'4','B',14,ink,'center')
    txt(x2-8,y+56,'¼','B',14,ink,'center')
    txt(x3,y+97,'1','B',14,ink,'center')
    txt(L+212,y+38,'One resolution per observer','B',14.2)
    txt(L+212,y+65,'4 × ¼ × 1 = 1','M',17,peacock)
    txt(L+212,y+92,'Change only Cleo’s last ratio','R',12.5,muted)
    txt(L+212,y+115,'4 × ¼ × 1.5 = 1.5','M',16,warm)
    y+=149
three()
P('Walk around the triangle and multiply. A fixed per-observer resolution enters once on top and once on the bottom, so every observer’s contribution must cancel. A persistent product of 1.5 would rule out this simple explanation, assuming steady comparisons and controlled errors.')
title('What the experiment would measure')
P('Calibrate on one set of marks. Predict the appearance of other marks before revealing the other book. Check the same rule across longer intervals and with a third observer. Measure the middle count independently. Computing it from the two outer numbers would guarantee the desired answer.')
P('A failure could reflect missed records, delays or changing resolutions. A successful test would establish a pattern in these records. Standard relativity already predicts that pattern for ideal clocks under the relevant conditions.')
call('The outstanding physics question','Which observable physical process is one hop? Until the model identifies it and predicts something that distinguishes it from existing physics, it is a candidate explanation of a mathematical pattern.')


start('Mathematical notes   /   A','The exact and approximate laws',
      'The first four results below have machine-checked integer versions in RecordClocks.lean.',True)
title('1    Two books and a symmetric midpoint')
P('Let f(i) be the first B entry containing A’s tag i, and g(j) the converse. Access persists. Within either book use index order. Across books, A(i) precedes B(j) when f(i) ≤ j. Use g for the reverse. Monotonicity and strict increase on positive round trips ensure consistency. Identify both zero entries and take f(0) = g(0) = 0. An echo has n = f(p), q = g(n) and p positive.')
P('For a time assignment S on ordered pairs, require additivity under pairwise sums, symmetry in the two labels, and S(a,a) = a. Adding (p,q) to (q,p) gives 2S(p,q) = p+q. Symmetry here means extending the convention to both orientations. The radar gap X = (q−p)/2 then gives T²−X² = pq. Defining n from its own count leaves n² = pq to prove.')
title('2    Exact blocks and necessity')
P('If f(mr) = g(mr) = ms for every integer m and positive block sizes r,s, then at marks where p and n are multiples of r, nr = ps and qr = ns. Hence n² = pq. Conversely, for any single positive echo, n² = pq is exactly the equality of its two observed factors n/p and q/n. Independent calibration matters.')
title('3    Bounded departures from the rule')
P('Suppose |f(i+j) − f(i) − f(j)| ≤ J and |f(i) − g(i)| ≤ E on the required range. Compute f(np) first as n blocks of p, then as p blocks of n. The two errors are at most (n−1)J and (p−1)J. Replacing f(n) by g(n) costs at most pE. Thus')
eq('|n² − pq|  ≤  (n + p − 2) J  +  p E',17,mint)
P('A common rule f(i) = g(i) = ceil(ki), k &gt; 1, has J = 1 and E = 0. For a finite test the argument can require data up to index np. With p ≤ n ≤ q and fixed J,E, the discrepancy divided by T² vanishes on long echoes.')
title('4    Why the exact microscopic model is rigid')
P('Suppose f = g is monotone, f(i) &gt; i and f(i)² = i f(f(i)) at every positive integer. The ratio f(i)/i stays constant along each orbit. Starting at a, the mth iterate is a times that ratio raised to m. A smaller starting index cannot have a larger ratio, since its orbit would overtake the larger one. Every index lies between 1 and an iterate of 1, so all ratios equal f(1), an integer. The speed fraction is (k²−1)/(k²+1), with k = f(1).',pad=0)

start('Mathematical notes   /   B','The order of two-channel records',
      'The primitive objects are possible summaries of readings. Two summaries are comparable if one can be extended to the other.',True)
P('Each new reading consists of two complex numbers a,b that encode magnitude and phase. Sum |a|² to get u, sum |b|² to get v, and sum the products of a with the conjugate of b to get x + iy. Here i² = −1. Store these totals in a Hermitian matrix H.')
rect(L,y,w,54,blue,6)
txt(L+32,y+33,'H =','M',17)
for xx,dx in [(L+79,5),(L+211,-5)]:
    line(xx,y+8,xx,y+46,ink,1.3)
    for yt in [y+8,y+46]: line(xx,yt,xx+dx,yt,ink,1.3)
for cx,t,s in [(112,22,'u'),(112,41,'x − iy'),(178,22,'x + iy'),(178,41,'v')]:
    txt(L+cx,y+t,s,'M',15,ink,'center')
txt(L+258,y+33,'det H = uv − x² − y²','M',17)
y+=64
P('A single reading adds the column (a,b) times its conjugate transpose. This increment is positive semidefinite, meaning every blended channel has nonnegative strength. Conversely, every positive semidefinite increment is a sum of at most two such contributions, by diagonalization. So H₁ ≤ H₂ precisely when H₂ − H₁ is positive semidefinite.')
title('The geometry in that choice of state')
P('For an increment, set T = (u+v)/2 and Z = (u−v)/2. Positivity is equivalent to T ≥ 0 and T² ≥ x²+y²+Z². The eigenvalues, the two diagonal readings after the overlap has been rotated away, are')
eq('p = T − R          q = T + R          R = √(x² + y² + Z²)',17)
P('Along the balanced reference summaries aI, p is the greatest a with aI ≤ H and q the least a with H ≤ aI. Here I is the two-by-two identity. Thus extremal access to one reference history gives the two radar labels. The labels are real thresholds until the discrete counts on page 13 calibrate them.')
title('A change of observer')
P('In a diagonal basis, replace u by ku and v by v/k for k positive. Keep both overlap components. This transformation preserves order, determinant and volume. Choosing k = √(v/u) balances a positive diagonal pair. For (16,4) the balanced pair is (8,8). In T,Z coordinates this is a Lorentz boost along one axis, up to sign convention.')
call('What the model assumes','An unnormalized two-channel complex summary carries the algebra of the Lorentz cone. The choice of order and the uniform sampling rule explain how this geometry can occur. Their physical origin remains open.')

start('Mathematical notes   /   C','Why longest histories scale',
      'Here is a short argument for the large-density claim. The proof uses probability to choose static worlds. All clocks within one world are fixed.',True)
P('Use dimension d = 2 for the two independent totals, or d = 4 for the full Hermitian summaries. Select records by a homogeneous Poisson process of unit density in the real entry coordinates. Counts in disjoint regions are independent and the mean count equals volume. Use strict interiors. Boundaries have zero volume. Let L(s) count the most interior records on a chain from zero to sI. Put h(s) = E[L(s)].')
title('A finite positive rate')
P('Concatenating the intervals of sizes s and t gives h(s+t) ≥ h(s)+h(t). To bound growth, use the monotone coordinates u,v in the first case, or u,v,T+x,T+y in the second. These last two are mixed channel strengths. The linear map has absolute Jacobian one. All d readings lie between 0 and s.')
P('Almost surely, a chain of length j increases in all d coordinates. In the enclosing cube, the expected number of such ordered tuples is (s<super>j</super>/j!)<super>d</super> by the Poisson factorial moment formula. Each coordinate contributes a factor 1/j! for sorting. This bounds the chance of a chain of at least j entries. For j &gt; 2es the bound is at most 2 raised to −dj since j! ≥ (j/e)<super>j</super>. Summing the tail gives at most linear growth. For s ≤ 1 use h(s) ≤ s<super>d</super>. Thus κ = sup h(s)/s over s &gt; 0 is finite and positive.')
title('Fluctuations become small compared with the count')
P('Fix any block size a. At least floor(s/a) disjoint translated blocks of size a fit end to end. Their independent longest counts add to a lower bound for L(s). By the law of large numbers, L(s)/s is at least h(a)/a minus any fixed tolerance with probability tending to one. Choose a so h(a)/a approaches κ. The expected shortfall below κ therefore tends to zero, since it is bounded by κ. The expected excess is no greater than the shortfall by definition of κ. Hence L(s)/s tends to κ in mean absolute error.')
title('From balanced records to arbitrary endpoints')
P('For positive definite H let r = √(det H) and take B to be the positive square root of H/r. The map M → B M B* takes rI to H and preserves order. It preserves volume too. In the eigenbasis of B the two diagonal entries scale by reciprocal factors and both overlap coordinates stay fixed. The diagonal case uses this rescaling directly. Thus the longest counts to H and rI have the same distribution.')
P('For density ρ, dilate all entries by ρ<super>1/d</super> to recover unit density. Divide the longest count by κ × ρ<super>1/d</super>. It tends to √(det H). A fixed endpoint hop adds one and disappears after rescaling. This proves the limit for any fixed positive interval.',pad=0)

start('Mathematical notes   /   D','How to check the experiments',
      'Both simulations use the same three marked endpoints, so the outside comparison stays fixed when the observer skips stops.',True)
P('For the main test use zero as origin, P = 0.25I, Q = I and B with diagonal entries 1 and 0.25 and zero overlap. These are the earlier labels divided by 16. For this B the coordinates (T,Z,x,y) are (0.625,0.375,0,0). P and Q are its extremal reference marks. Each world is a single sample in the interval from zero to Q.')
P('The reference visits P and Q. Count the longest interior chain to P plus one as p. Add the longest interior chain from P to Q plus one to get q. The visitor’s n counts the longest interior chain from zero to B plus one. Named endpoints are probes, excluded from the random interiors. Several chains may maximize a count. The sparse alternative keeps every second stop and the endpoint, giving ceil(n/2).')
eq('p : n : q    →    0.25 : 0.50 : 1        n / T    →    0.80',16,mint)
P('The ratios follow by the simultaneous large-density limit for the three intervals. No independence between those three counts is required. The simulation table reports the ratio of sample means. A second statistic uses the mean of |n² − pq| / T². The following standard errors quantify Monte Carlo variation in this second statistic.')
table(['Model','256','4,096','65,536','1,048,576'],[
    ['Two lists','0.0030','0.0025','0.0013','0.0021'],
    ['Two channels','0.0052','0.0055','0.0061','—']],[.265,.17,.17,.17,.225],12.2,25)
title('Checks and reproduction')
P('Run count-histories.js with Node.js. It fixes a seed per size. The sorted two-list test finds a longest increasing subsequence. The channel test uses dynamic programming. Both are checked against exhaustive predecessor scans on small samples. A determinant test checks the order comparison.')
P('The channel sampler draws raw strengths from [0,1] and both overlap components from [−0.5,0.5]. It accepts a summary only if its matrix and the remainder up to I are both positive definite. The maximum possible overlap is 0.5. This rejection step gives uniform volume in the original entries.')
cap('RecordClocks.lean uses Lean 4.37.1 and Std. Run lean RecordClocks.lean. Its 35 checked results include the book argument, rigidity, error bounds, loop calibration and channel identities. Page 13 is a separate written proof.')


start('Mathematical notes   /   E','Changing the test',
      'A different orientation should give the same answer. A different separation should change it. Finite records can obscure both effects.',True)
P('Write a channel record as (u, v, x, y). The program finds the two outer tags by scanning the seventeen balanced markers from 0 to 16. It checks which batches can be appended in each direction. All three examples land exactly on marker boundaries.')
table(['Record in sixteenths','Outer tags','Prediction','Observed','Std. error'],[
    ['(16, 4, 0, 0)','4 and 16','0.800','0.808','0.0049'],
    ['(12, 8, 4, 4)','4 and 16','0.800','0.803','0.0048'],
    ['(16, 9, 0, 0)','9 and 16','0.960','0.987','0.0040']],[.265,.185,.19,.18,.18],12.5,27)
cap('Ratio of mean n to mean T across 100 worlds per row, each with a mean of 65,536 interior records. Approximate standard errors from the paired residuals n − (mean n / mean T) × T, scaled by the mean T and the square root of the number of worlds.')
P('In the middle row all three contrasts are active. Their sizes in sixteenths are 2, 4 and 4. Squaring and adding gives 36, exactly as for 6, 0 and 0. The order test used only raw totals and overlaps to select paths.')
P('<b>The third row misses the limiting answer by more than six standard errors.</b> At the three tested sizes its measured ratios were 1.000, 1.000 and 0.987. The reference clock and the visitor use different subdivisions, and each counts whole endpoint hops. The limit theorem gives no guarantee of small bias at these sizes. This is one reason to report the miss alongside the closer examples.')
title('A sharper test for the separate rounding model')
P('If both books use the same fixed conversion k and always round up to the next whole entry, each observation i → j demands (j−1)/i &lt; k ≤ j/i. All these intervals must overlap. One incompatible tag can defeat the model. This rule is specific to the rounding model, independent of the random-world tests above.')
eq('−p  <  n² − pq  <  n',17,mint)
P('Indeed n = kp+a and q = kn+b with both errors at least zero and below one. Then n²−pq = na−pb. The Lean proof ceiling_bound checks the rational version. If p ≤ n ≤ q, the absolute discrepancy divided by T² is below 1/p, since 4pq ≤ (p+q)².',pad=0)

start('Mathematical notes   /   F','Calibrating a short clock',
      'When a short clock misses a long-run prediction, we can check the geometry separately from the assumption that every clock reads proportionally.',True)
P('Take the last example on page 15. Alice’s balanced clock passes through tag 9 and ends at 16, giving two legs of lengths 9 and 7. Bea’s strengths are 16 and 9 with no overlap. Which balanced clock would match hers?')
eq('16 × 9  =  144  =  12 × 12',18,mint)
P('The order and volume preserving transformation on page 13 turns Bea’s interval into a balanced interval of size 12. It preserves the entire probability distribution of longest counts at <b>any</b> density. The simpler rule “double the size, double the count” holds only in the dense limit.')
P('Build fresh balanced clocks. Write M(a) for their average count at size a. Alice’s midpoint averages M(9) + M(7)/2. Bea’s predicted average is M(12). No multiplier is fitted to the original experiment.')
table(['Mean records','Trials','Calibrated','Original','SE cal.','SE orig.'],[
    ['256','4,000','1.001','1.000','0.0028','0.0031'],
    ['4,096','1,200','0.995','1.000','0.0027','0.0036'],
    ['65,536','250','0.990','0.987','0.0029','0.0040']],[.218,.13,.19,.16,.15,.152],12.2,25)
cap('The last two columns give approximate standard errors for the independent estimates. A calibration run uses three fresh worlds per trial. Each balanced interval of side a receives a Poisson population with mean equal to the full mean times (a/16)⁴.')
call('What changed at 65,536 records?','The independent clocks gave 25.032 hops for Bea and a midpoint of 25.282 for Alice. Their ratio of 0.990 is close to the observed 0.987. The gap is about 0.6 combined standard errors. The discrepancy with 0.960 is consistent with the effect of using short, discrete clocks.')
title('Reproduce the two checks')
P('Run <b>node count-histories.js</b> for the first test or <b>node count-histories.js --calibrate</b> for the independent clocks. Add <b>--quick</b> for a small demonstration. The two runs use separate pseudorandom streams.')

start('Mathematical notes   /   G','Which clock does the equation read?',
      'The distinction between two different routes and two different resolutions of a single route matters most when observers meet again.',True)
title('A route with a turn')
P('In the flat continuum interpretation, two events fix the largest inertial clock reading. For a route that changes direction, apply the formula to each steady piece and add the readings. For example, take five reference ticks to go three distance units out, then five to return. Use units with C = 1.')
table(['Leg','Reference ticks','Signed change','Traveller ticks'],[
['Out','5','+3','√(25 − 9) = 4'],['Back','5','−3','√(25 − 9) = 4'],['Total','10','0','4 + 4 = 8']],[.18,.27,.25,.30],12.2,25)
P('A clock staying at the origin accumulates 10. Applying the formula just once to the end points of the returning journey gives that 10, because it loses the turn. This also explains why Alice’s outer numbers cannot fix a freely chosen history.')
title('A change of resolution')
P('Write a and b for the measured outbound and return multipliers. Then n = ap and q = bn. The ratio n²/(pq) is exactly a/b. Suppose A and B make rA and rB internal entries per ideal tick, respectively. If the ideal directional conversion is k each way, a = k rB/rA and b = k rA/rB. So a/b = (rB/rA)².')
P('For three clocks let R(AB) denote the ratio of the two measured multipliers for A and B. A single resolution per book is possible precisely when the following product equals one, assuming positive constant factors and testing only this pairwise rescaling condition.')
eq('R(AB) × R(BC) × R(CA) = 1',17,mint)
P('Necessity follows by cancellation. For sufficiency set the squared resolution of A to one, B to R(AB), and C to R(AB)R(BC). The last comparison follows from the product. A common rescaling stays undetermined. This test checks calibration consistency. Additional requirements would be needed for all three motions to fit the same spacetime.')
cap('The counterexample on page 4 separates a changed sampling density from physical elapsed time. The out-and-back example here changes the actual path. Identical destinations alone cannot tell those mechanisms apart.')

start('Reading and provenance','Where the ideas came from',
      'The derivations combine established mathematics with a proposed interpretation of fixed histories. The titles below are clickable.',True)
def source(label,by,desc,url):
    global y
    size=min(13.9,(w-5)/pdfmetrics.stringWidth(label,'B',1))
    txt(L,y+size,label,'B',size,peacock)
    c.linkURL(url,(L,H-y-size-4,L+pdfmetrics.stringWidth(label,'B',size),H-y+2),relative=0,thickness=0)
    y+=size+5
    y+=wrap('<b>'+by+'</b>  '+desc,L,y,w,11.9,15.2,'R',muted)+12
source('Bondi’s k-factor and time dilation','University of Oxford, Lecture 3, pp. 15–16.',
       'The direct physical analogue of the two-book calculation. It uses exchanged light signals and explicitly states the observer assumptions.',
       'https://people.maths.ox.ac.uk/lmason/Sr/sr06.pdf#page=15')
source('A Potential Foundation for Emergent Space-Time','K. H. Knuth and N. Bahreyni.',
       'Coordinated chains, interval pairs and the product of two projections. See pp. 17–19 for a related derivation from order.',
       'https://arxiv.org/abs/1209.0881')
source('A 2D model of Causal Set Quantum Gravity','G. Brightwell, J. Henson and S. Surya.',
       'Two independent orderings and their equivalence to uniform random records in a two-dimensional spacetime interval. See pp. 5–6 and 10.',
       'https://arxiv.org/abs/0706.0375')
source('Box-spaces and random partial orders','B. Bollobás and G. Brightwell, 1991.',
       'General longest-chain scaling for random ordered sets. Page 13 gives a direct argument specialized to the two examples in this note.',
       'https://doi.org/10.1090/S0002-9947-1991-0986685-9')
source('Structure of random discrete spacetime','G. Brightwell and R. Gregory, 1991.',
       'How properties of a continuum metric may be estimated from a random discrete causal order.',
       'https://doi.org/10.1103/PhysRevLett.66.260')
source('Projective Points Over Matrices and Their Separability Properties','A. F. Agnew, M. Rathbun and W. Terry, 2022.',
       'The correspondence between positive Hermitian matrices and future-pointing spacetime vectors.',
       'https://doi.org/10.1007/s00006-022-01212-4')
source('Arithmetic tensor geometry','OpenAI, December 2026.',
       'The wire-cost result that prompted the question. It measures shared indices under particular algebraic rules. The record argument here requires no wire price.',
       'https://github.com/openai/math/tree/main/preprints/Arithmetic-tensor-geometry-December-11-2026')
source('Three-relay geometry and special relativity','A. Madhusudanan, December 2026.',
       'The relay construction begins with spherical signal reach in Euclidean space and compares maxima across frames. The echo construction instead postulates regular cross-references.',
       'https://github.com/amazedsaint/atg-special-relativity')
call('About Record Clocks','The study began with Mathilde’s intuition about time and resolution. The text, mathematics, proofs and simulations were developed with AI assistance. The original writing and diagrams are available under CC0 1.0.')
end()
c.save()
