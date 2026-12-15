"""Build the two editable 16:9 presentations. Run from repository root."""
from pathlib import Path
import os
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from PIL import ImageFont, Image
from functools import lru_cache

OUT = Path("docs/presentation")
MEDIA = OUT / "media"
INK, DARK, TEAL, MINT = "102F36","0C3037","00665D","9AE7CB"
GOLD, PAPER, WHITE, GRAY = "FFC76A","FAF8F0","FFFFFF","415C60"
LIGHT, RULE, DEEP = "DCEEE6","BCD1CA","19464A"
SITE="https://accessproof-dun.vercel.app"
REPO="https://github.com/GauravSRC/accessproof"
DOCS=REPO+"/blob/main/docs/"
SOURCE=REPO+"/blob/main/apps/android/app/src/main/java/org/accessproof/mobile"
PRIOR="https://pubmed.ncbi.nlm.nih.gov/39533904/  •  https://www.iqgeo.com/products/netlux-ai"
FONT=Path(os.environ["WINDIR"])/"Fonts"
MEASURES=[]
C=RGBColor.from_string
P=Pt

@lru_cache(None)
def font(face,bold,size):
    return ImageFont.truetype(str(FONT/({'Arial':['arial','arialbd'],'Georgia':['georgia','georgiab']}[face][int(bold)]+'.ttf')),int(size*4))

def split(s,n,f,b,w):
    measure=font(f,b,n)
    lines=[]
    for paragraph in s.split('\n'):
        line=''
        for word in paragraph.split():
            new=(line+' '+word).strip()
            if line and measure.getlength(new)/4>w*.975:
                lines.append(line)
                line=word
            else:
                line=new
        lines.append(line)
    return lines

def txt(x,y,w,s,n=18,c=INK,b=False,f='Arial',align='left',lead=1.19,link=None):
    lines=split(s,n,f,b,w)
    h=n*lead*len(lines)
    box=sl.shapes.add_textbox(P(x),P(y),P(w),P(h+3))
    box.name=s[:55]
    tf=box.text_frame
    tf.word_wrap=False
    tf.auto_size=None
    tf.margin_top=tf.margin_bottom=tf.margin_left=tf.margin_right=0
    tf.vertical_anchor=MSO_ANCHOR.TOP
    p=tf.paragraphs[0]
    p.space_before=p.space_after=P(0)
    p.line_spacing=P(n*lead)
    p.alignment={'left':PP_ALIGN.LEFT,'center':PP_ALIGN.CENTER,'right':PP_ALIGN.RIGHT}[align]
    for i,line in enumerate(lines):
        if i:p.add_line_break()
        r=p.add_run()
        r.text=line
        r.font.name=f
        r.font.size=P(n)
        r.font.color.rgb=C(c)
        r.font.bold=b
    if link:box.click_action.hyperlink.address=link
    MEASURES.append((len(deck.slides),x,y,w,h,s[:22]))
    return y+h

def shape(x,y,w,h,c,kind=MSO_SHAPE.RECTANGLE):
    q=sl.shapes.add_shape(kind,P(x),P(y),P(w),P(h))
    q.fill.solid()
    q.fill.fore_color.rgb=C(c)
    q.line.fill.background()
    q.shadow.inherit=False
    return q

def rule(x,y,w,c=RULE,h=1):shape(x,y,w,h,c)
def arrow(x,y,c=TEAL):shape(x,y,23,14,c,MSO_SHAPE.RIGHT_ARROW)
def num(x,y,s,c=TEAL,t=WHITE,d=31):
    shape(x,y,d,d,c,MSO_SHAPE.OVAL)
    txt(x,y+d*.19,d,str(s),d*.45,t,True,align='center')
def image(name,x,y,w,h):
    path=MEDIA/(name+'.png')
    with Image.open(path) as im:
        iw,ih=im.size
    k=min(w/iw,h/ih)
    pic=sl.shapes.add_picture(str(path),P(x+(w-iw*k)/2),P(y+(h-ih*k)/2),P(iw*k),P(ih*k))
    pic.name="Public website · "+name
    pic._element.nvPicPr.cNvPr.set("descr","Screenshot of the AccessProof synthetic library ramp walkthrough, "+name)
def mark(x,y,accent=TEAL):
    for dx,dy in [(0,0),(1,0),(0,1),(1,1)]:
        shape(x+dx*15,y+dy*20,8,3,accent)
        shape(x+dx*20,y+dy*15,3,8,accent)
    shape(x+8,y+8,7,7,accent,MSO_SHAPE.OVAL)

def start(tag,title,notes,source=None,dark=False,summary=None):
    global sl,fg,muted,accent
    sl=deck.slides.add_slide(deck.slide_layouts[6])
    sl.background.fill.solid()
    sl.background.fill.fore_color.rgb=C(DARK if dark else PAPER)
    fg,muted,accent=(WHITE,"C3DDD5",MINT) if dark else (INK,GRAY,TEAL)
    mark(44,28,accent)
    txt(78,30,240,"AccessProof",15,fg,True)
    txt(343,32,571,tag.upper(),11,accent,True,align='right')
    if title:
        end=txt(44,69,880,title,33,fg,True,'Georgia')
        if end>115:print('Title wrap',title)
    if summary:txt(45,120,864,summary,16,muted)
    rule(44,491,870,"386264" if dark else RULE)
    txt(45,501,720,"outlier     /     Open Innovation     /     iQOO Builders Cup",11,muted,True)
    txt(790,499,124,f'{len(deck.slides):02}   /   {count:02}',12,accent,True,align='right')
    times=[30,40,35,40,35,35,50,40,40,45,45,45,35,25] if count==14 else [18,20,22,23,20,17]
    sl.notes_slide.notes_text_frame.text=f"Allow {times[len(deck.slides)-1]} seconds.\n\n"+notes+"\n\nSources and evidence\n"+(source or DOCS+'DEPLOYMENT_STATUS.md')

def row(x,y,w,title,body,dark=False):
    rule(x,y,w,"416566" if dark else RULE)
    txt(x,y+11,w,title,19,fg,True)
    txt(x,y+41,w,body,15.5,muted)
def box(x,y,w,h,t,d,bg=LIGHT):
    shape(x,y,w,h,bg)
    txt(x+12,y+12,w-24,t,17,WHITE if bg==TEAL else INK,True,align='center')
    txt(x+9,y+40,w-18,d,14,WHITE if bg==TEAL else INK,align='center')
def quote(s,y=430):
    shape(45,y,5,31,GOLD if fg==WHITE else TEAL)
    txt(61,y+1,848,s,18,fg,True)
def new(n):
    global deck,count
    count=n
    deck=Presentation()
    deck.slide_width,deck.slide_height=P(960),P(540)
    deck.core_properties.author="Team outlier"
    deck.core_properties.title="AccessProof | "+("Technical presentation" if n>6 else "Two-minute pitch")
    deck.core_properties.last_modified_by="Team outlier"

def save(stem):
    assert len(deck.slides)==count
    deck.save(OUT/('AccessProof_'+stem+'.pptx'))
    print(stem,len(deck.slides),"slides")
    for page,x,y,w,h,s in MEASURES:
        if y+h>535 or x+w>958:print('Check boundary',page,s)
    MEASURES.clear()

new(14)
start('01    /    The campus entrance',None,
"""Imagine taking over the afternoon facilities shift. The morning photo shows an entrance. The new photo shows a chair. Before asking anyone to return, you need to know whether the two photos even cover the same surface. AccessProof helps an operator bring back a comparable record. This presentation uses illustrations from our actual website. We have no physical-phone footage or field results.""",SITE,True)
txt(44,117,442,'AccessProof',55,WHITE,True,'Georgia')
txt(46,205,411,'Offline AI for repeatable\naccess inspections',26,MINT,True)
txt(46,300,398,'A campus team needs a reliable way to compare the same approach across shifts.',19,WHITE)
txt(46,417,414,'Gaurav Singh   /   IIT (BHU) Varanasi',15,MINT,True)
image('chair-scene',478,96,435,320)
txt(479,421,434,'Web illustration   /   Library ramp',13,"C3DDD5",align='center')

start('02    /    The problem','What changed between visits?',
"""Yesterday a volunteer photographed the entire approach. Today a colleague stands two metres closer. The new picture could show a chair, yet leave out the narrowing near the bottom of the ramp. Put these two synthetic examples side by side. The doorway, rails and outlined area are visible in both. That makes the question about the chair easier to ask. It still takes an on-site check to establish usable clearance.""",SITE)
for i,(name,label) in enumerate([('reference-scene','01    Reference view'),('chair-scene','02    Return visit')]):
    x=45+i*446
    txt(x,127,410,label,17,TEAL,True)
    image(name,x,160,421,272)
txt(45,446,868,'A different camera position can hide a change. Match the rails and the full approach first.',16,INK,True)

start('03    /    Existing work','What would a reviewer need tomorrow?',
"""Photo checklists give teams a location and a note. Research on sidewalk mapping already uses smartphone imagery. Products in other industries already check the quality of field photos. We make no claim that any one of those ideas is new. Our test is narrower. At a named entrance, does the combination of a repeat view, a retake prompt and an operator decision improve the record that the next shift receives?""",PRIOR+'\n'+DOCS+'RESEARCH_LEDGER.md')
for i,(a,b,c) in enumerate([
('Photo checklist','Record a visit','A location and a note can still leave the camera position ambiguous.'),
('Sidewalk mapping','Survey a route','Morra and colleagues analyse smartphone imagery to map sidewalk features.'),
('Field photo checks','Check the capture','IQGeo describes image checks for telecom and utility field work.')]):
    x=45+i*296
    rule(x,154,273,TEAL,3)
    txt(x,171,265,a,15,TEAL,True)
    txt(x,210,273,b,21,INK,True,'Georgia')
    txt(x,257,260,c,17,GRAY)
shape(45,374,869,93,LIGHT)
txt(64,389,820,'Our question',14,TEAL,True)
txt(64,416,826,'Can a second reviewer compare the same area without asking for a return trip?',18,INK,True)

start('04    /    The operator journey','One checkpoint, two shifts',
"""A checkpoint is a named view of a small area. The first operator saves a reference picture and a marked region. Later operators line up that picture over the preview. They verify the area themselves, scan, then inspect the result. They can correct it or write down something the detector does not support. Saving finishes the local job. Upload needs a separate decision and a workspace account.""",DOCS+'ARCHITECTURE.md')
for i,(title,body) in enumerate([
('Register','Name the entrance and trace the area on a reference photo.'),
('Revisit','Line up landmarks and confirm the same area is visible.'),
('Detect locally','Scan suitable frames for chairs and bicycles.'),
('Review','Check the picture. Correct a finding or add a note.'),
('Save','Reopen the reference, visit and decision in local history.'),
('Share by choice','Authorise two images and the record for one workspace.')]):
    x=45+(i%3)*296
    y=146+(i//3)*161
    rule(x,y+16,270,RULE)
    num(x,y,i+1,TEAL if i<5 else GOLD,WHITE if i<5 else INK)
    txt(x,y+43,270,title,21,INK,True)
    txt(x,y+78,259,body,16,GRAY)
txt(45,457,852,'Steps 1–5 work offline. Only the final step needs an account and a connection.',15,TEAL,True)

start('05    /    Android capture','The operator matches the view',
"""The Android camera supplies upright images for both preview and analysis. A person taps between three and ten corners around a convex shape. That means an outline with no inward dents. The app stores fractions of the image dimensions so the outline scales with the image. On a return visit a translucent reference helps the operator match position. A sharp frame can still point in the wrong direction, so human confirmation matters.""",SOURCE+'/MainActivity.kt\n'+SOURCE+'/Geometry.kt',True)
image('reference-scene',45,143,425,292)
txt(48,446,420,'Reference area   /   Synthetic web illustration',13,MINT)
row(511,139,400,'Mark a region','Tap 3–10 corners around a convex area covering at least 2% of the image.',True)
row(511,248,400,'Align landmarks','Use the saved overlay to match the doorway, rails and lower edge.',True)
row(511,357,400,'Confirm the match','Check coverage before scanning. The phone cannot infer physical clearance.',True)

start('06    /    Evidence quality','When should the operator retake?',
"""CameraX keeps the latest camera frame instead of building a backlog. The quality meter samples a small brightness image. It checks light levels, changes since the previous image and the scan anchor, an edge-based sharpness measure, and rotation if a gyroscope is available. These thresholds are provisional. A dim scene can hide an object. During a scan a quality failure interrupts the window, so the operator has to realign.""",SOURCE+'/Camera.kt\n'+SOURCE+'/Inspection.kt')
for i,(a,b) in enumerate([('Camera','Latest upright\nframe'),('Quality check','Light, edges\nand motion'),('Local model','One call\nat a time'),('Review','Five suitable\nobservations')]):
    x=45+i*224
    box(x,152,195,96,a,b,TEAL if i==1 else LIGHT)
    if i<3:arrow(x+198,192)
shape(364,248,3,43,TEAL)
shape(359,285,13,12,TEAL,MSO_SHAPE.ISOSCELES_TRIANGLE).rotation=180
shape(45,303,866,101,"F9E8C9")
txt(62,318,810,'If the view fails the check, pause and realign.',20,INK,True)
txt(62,355,827,'Add light for a dark scene. Hold still for motion. Wait for focus if the image is soft.',16,INK)
txt(46,434,861,'The camera preview continues while the detector is busy. Poor evidence requires another look.',15,GRAY)

start('07    /    On-device inference','Five views produce one review image',
"""EfficientDet-Lite0 is a compact object detector packaged with the Android app. INT8 refers to its quantised model. The LiteRT interpreter uses two processor threads. The app resizes each selected frame to 320 by 320 pixels. It filters for chairs and bicycles, removes strongly overlapping boxes of the same class and checks overlap with the marked region. A track groups similar boxes across the scan. The image with the most candidates wins, with ties going to the latest. The drawing is an example, not a test result.""",SOURCE+'/Detector.kt\n'+SOURCE+'/Decode.kt\n'+SOURCE+'/Inspection.kt')
txt(45,133,866,'EfficientDet-Lite0 INT8   /   LiteRT 1.4.2   /   Android processor   /   No network call',17,TEAL,True)
for i in range(5):
    x=45+i*176
    shape(x,186,158,94,TEAL if i==3 else LIGHT)
    rule(x+14,256,127,"80B9A9",2)
    for j in range([0,1,1,2,1][i]):
        ax=x+26+j*56
        for dx,dy,w,h in [(0,0,36,3),(0,0,3,42),(33,0,3,42),(0,39,36,3)]:
            shape(ax+dx,206+dy,w,h,GOLD if i==3 else TEAL)
    txt(x,291,158,('04   /   KEEP' if i==3 else '0'+str(i+1)),14,TEAL if i==3 else GRAY,True,align='center')
txt(45,327,858,'Illustrative scan. Repeated boxes are grouped. Only candidates on the selected image remain.',15,GRAY)
quote('One call at a time, at least 180 ms apart by camera timestamp.',386)
txt(61,430,848,'That minimum interval is a scheduling rule. Latency and energy use still need measurement.',15,GRAY)

start('08    /    The review decision','What should a person do next?',
"""These are screenshots of the three actual web examples. They illustrate how to interpret an observation. They are not camera captures or measured detector outputs. A chair near a rail may not obstruct the path. A carton may be relevant even if no supported object appears. The reviewer can record it manually. An inadequate view calls for another capture. Preserve the machine state separately from the human response.""",SITE+'\n'+SOURCE+'/Storage.kt')
for i,(key,action) in enumerate([('reference','Look for missed items.'),('chair','Check the chair in context.'),('low-light','Improve light and retake.')]):
    x=44+i*296
    image(key,x,131,275,283)
    txt(x,433,278,action,15,TEAL,True,align='center')

start('09    /    Architecture','The phone owns the inspection',
"""The main path stays on Android. CameraX handles the camera, LiteRT runs inference, and Room indexes the records beside private image files. An operator can stop here. If a team needs the visit, a separate queue binds it to an account and workspace. Supabase controls identity, database access and private file storage. The signed-in browser verifies the images. The anonymous website only serves illustrations and documents.""",DOCS+'ARCHITECTURE.md')
txt(45,135,849,'ON ANDROID     /     AVAILABLE OFFLINE',13,TEAL,True)
for i,(a,b) in enumerate([('CameraX','Reference\nand revisit'),('Local analysis','Quality checks\nthen LiteRT'),('Operator','Review, correct\nand save'),('Local history','Room index and\nprivate images')]):
    x=45+i*224
    box(x,164,195,91,a,b,TEAL if i==3 else LIGHT)
    if i<3:arrow(x+198,201)
rule(45,290,634,TEAL,1)
shape(813,255,3,89,TEAL)
shape(806,332,17,14,TEAL,MSO_SHAPE.ISOSCELES_TRIANGLE).rotation=180
txt(45,306,685,'OPTIONAL TEAM REVIEW     /     SIGN-IN AND EXPLICIT APPROVAL',13,TEAL,True)
for i,(a,b) in enumerate([('Private web console','Authorised member checks both images.'),('Supabase','Auth, database and private file storage.'),('Upload queue','Bind the visit to a user and workspace.')]):
    x=45+i*298
    box(x,351,268,94,a,b,"F7E8CB" if i==2 else "E4E9E5")
    if i<2:shape(x+271,390,23,14,TEAL,MSO_SHAPE.LEFT_ARROW)

start('10    /    Trust and recovery','An interrupted upload stays incomplete',
"""The owner signs in and creates a workspace. The phone reserves the whole record and both expected files. If the connection fails after one file, the record does not enter the completed list. The original account can retry with the same payload. The phone compares the downloaded bytes before completing the visit. The service checks file type and length. The browser independently checks the path, byte length, SHA-256 fingerprint and whether it can decode each image.""",REPO+'/tree/main/supabase\n'+SOURCE+'/SyncApi.kt',True)
for i,(a,b) in enumerate([('Reserve','Bind the workspace, author and visit.'),('Upload','Send the reference and visit JPEGs.'),('Check','Download and compare both files.'),('Finish','Publish the completed record.')]):
    x=45+i*224
    box(x,155,195,101,a,b)
    if i<3:arrow(x+198,195,MINT)
shape(364,256,3,46,GOLD)
shape(141,300,226,3,GOLD)
shape(141,277,3,26,GOLD)
shape(135,263,15,15,GOLD,MSO_SHAPE.ISOSCELES_TRIANGLE)
txt(388,286,525,'Interrupted? Retry with the same account and payload.',16,GOLD,True)
rule(45,346,866,'386264')
txt(45,367,862,'A different identity cannot take over the queued visit.',23,WHITE,True)
txt(45,415,855,'Private membership controls access. The browser verifies both files before displaying them.',16,"C3DDD5")

def matrix():
    labels=[('Local Android','9 unit tests passed','Geometry, decoding and retry logic'),
            ('Android emulator','7 tests passed','Offline capture through reopened history'),
            ('Live service','2 ordinary accounts','Private reads, denial and retry with 2 JPEGs'),
            ('Physical handset','Pending','Camera, real transfer, heat and battery')]
    for x,w,s in [(47,217,'ENVIRONMENT'),(265,218,'EVIDENCE'),(504,405,'SCOPE')]:
        txt(x,145,w,s,13,TEAL,True)
    for i,(a,b,c) in enumerate(labels):
        y=176+55*i
        if i==3:shape(44,y,870,54,'FAE9CB')
        rule(45,y,868)
        txt(50,y+17,208,a,16,INK,True)
        txt(265,y+17,228,b,15,TEAL if i!=3 else INK,True)
        txt(503,y+17,405,c,15,INK)
    quote('These checks establish behaviour. Field accuracy remains unknown.',424)

start('11    /    Verification','What has been tested?',
"""The JVM is the Java Virtual Machine used to run local tests. Seven additional tests exercised instrumented Android behaviour in an emulator, including a fixed camera input and an offline save. Separately, a browser and ordinary user requests tested the hosted service. A partial transfer stayed incomplete, retry yielded one visit with two images, and the second account could read them only after a grant. We have no handset performance data.""")
matrix()

start('12    /    Proposed study','Can a reviewer use the record?',
"""Our primary measure is usable records divided by all attempts, including abandoned ones. Two reviewers judge the same area independently. Compare a photo checklist, a fixed-rate detector and the guided method. Keep locations and adjacent frames together to avoid leaking test cases into tuning. The clip study measures detection. Separate, counterbalanced live tasks measure effort. No clips have been collected for this proposed study.""",DOCS+'EVALUATION_PLAN.md')
txt(45,130,870,'Proposed sample     /     8 checkpoints × 10 clips each     /     80 clips in total',18,TEAL,True)
for i,(n,label,fill) in enumerate([(4,'40   Development',TEAL),(2,'20   Tuning',LIGHT),(2,'20   Held out',GOLD)]):
    x=[45,477,693][i]
    shape(x,182,108*n-4,55,fill)
    txt(x,197,108*n-4,label,18,WHITE if i==0 else INK,True,align='center')
for i,label in enumerate(['A','B','C','D','E','F','G','H']):
    txt(45+i*108,246,104,label,14,GRAY,True,align='center')
row(45,297,408,'Compare three approaches','Photo checklist, fixed-rate detector and guided capture. Keep whole sites together.')
row(491,297,417,'Count every attempt','Two reviewers judge usable records. Measure retakes, errors and review time.')
txt(45,445,866,'Separate handset trials will measure feedback delays, heat and battery use.',16,TEAL,True)

start('13    /    Adoption hypothesis','Would a facilities team keep using it?',
"""The intended user is a staff member or volunteer already making rounds. A campus facilities lead might sponsor a supervised trial if a better record reduces clarification calls and repeat trips. The potential service would cover setup, training and supported review. There is no revenue or customer claim. We would compare time saved against added capture time and the burden of consent, deletion and access control. Commercial use would require separate hosting terms.""",DOCS+'IDEA.md\n'+DOCS+'FREE_TIER.md')
txt(45,158,352,'One entrance.\nTwo shifts.\nOne handover.',34,TEAL,True,'Georgia',lead=1.25)
txt(45,328,337,'Start with a permitted staging area and a facilities lead willing to observe the process.',18,GRAY)
row(450,140,461,'Test the value','Do comparable visits reduce clarification calls enough to justify the capture time?')
row(450,247,461,'Test the support model','Ask whether training, checkpoint setup and private review justify a service agreement.')
row(450,354,461,'Set conditions for expansion','Require consent, retention rules and offboarding. No customers or revenue are assumed.')

def close(title,short=False):
    start('Next steps    /    Public demonstration',title,
"""Ask the audience to switch between Reference, Chair and Low light on the public site. The illustrations show what the decisions mean. The next milestone is an externally observed Android trial followed by the proposed checkpoint study. The repository holds the technical report, reproducible tests and source. The private review console requires a pilot account. AccessProof assists inspection. It cannot determine compliance or direct someone along a route.""",SITE+'\n'+REPO,True)
    image('homepage',444,150,469,270)
    txt(447,424,459,'Live website capture   /   Synthetic walkthrough',13,MINT,align='center')
    txt(45,159,372,('Test on a physical phone, then compare 80 proposed clips across eight checkpoints.' if short else 'Next, test the full journey on a phone and ask two reviewers to compare the evidence.'),21,WHITE,True)
    txt(45,277,369,'PUBLIC WALKTHROUGH',12,GOLD,True)
    txt(45,301,383,'accessproof-dun.vercel.app',18,WHITE,True,link=SITE)
    txt(45,351,360,'CODE AND TECHNICAL REPORT',12,GOLD,True)
    txt(45,375,389,'github.com/GauravSRC/accessproof',17,WHITE,True,link=REPO)
    txt(45,451,850,'AccessProof cannot certify accessibility, measure clearance or provide navigation.',15,MINT,True)

close('Try the same view three ways')
save('Final_Presentation')

new(6)
start('Two-minute pitch    /    Open Innovation',None,
"""A volunteer returns to the library after an event. There is a chair near the ramp, but was it outside the earlier picture? Campus teams need handovers that show the same approach. AccessProof helps them repeat the view and review the change.""",SITE,True)
txt(45,99,436,'AccessProof',50,WHITE,True,'Georgia')
txt(45,179,397,'Did the chair move, or did the camera?',29,MINT,True)
txt(45,289,375,'Campus facilities teams need the same part of the entrance in both pictures.',20,WHITE)
txt(45,421,430,'Gaurav Singh   /   IIT (BHU) Varanasi',15,MINT,True)
image('chair',488,68,406,402)

start('The solution','Give the next shift a reference',
"""Save the doorway, the rails and the inspection area. Return to the same spot and use the overlay to match the picture. The operator reviews the model suggestion and saves the visit. Optional team sharing requires a separate choice.""",SITE+'\n'+DOCS+'ARCHITECTURE.md')
image('reference-scene',45,142,388,265)
txt(47,422,402,'Synthetic reference   /   Public web example',13,TEAL,True)
for i,(a,b) in enumerate([('Register','Name the checkpoint and mark its area.'),('Revisit','Line up the view and scan locally.'),('Review','Check suggestions and record corrections.'),('Save or share','Keep history offline. Share only by choice.')]):
    y=134+83*i
    num(468,y,i+1)
    txt(515,y,388,a,19,INK,True)
    txt(515,y+31,395,b,15.5,GRAY)

start('Phone and AI','What the phone can see',
"""A local model suggests chairs and bicycles. The phone checks light, focus and movement. It groups sightings across five suitable frames. One model call runs at a time. Even when nothing is detected, a person must check for other hazards.""",SOURCE+'/Camera.kt\n'+SOURCE+'/Decode.kt')
for i,(name,a,b) in enumerate([('low-light-scene','Retake','Dark, soft or moving frames need a better view.'),('chair-scene','Inspect','EfficientDet-Lite0 flags only chairs and bicycles for review.'),('reference-scene','Check for misses','An empty result cannot establish that a route is usable.')]):
    x=45+295*i
    image(name,x,135,275,187)
    txt(x,338,274,a,20,TEAL,True)
    txt(x,373,272,b,16,INK)
txt(45,454,871,'Web illustrations   /   The Android app groups repeated sightings over five suitable frames.',14,GRAY)

start('Evidence','Offline capture and private review',
"""The app saved and reopened an offline inspection in the Android emulator. The hosted test used two accounts. An interrupted upload stayed incomplete. A retry produced one record with both images. The second account could read it after an explicit grant. Real phone measurements are still pending.""")
matrix()

start('The next decision','Is the extra capture time worthwhile?',
"""Existing mapping and image quality systems show the underlying ideas have precedents. We combine a fixed reference, retake guidance and a saved human decision. A facilities lead might support setup and training if this saves repeat trips. A supervised trial is needed to test that hypothesis.""",PRIOR+'\n'+DOCS+'EVALUATION_PLAN.md')
txt(45,153,399,'A named checkpoint gives every visit the same question.',30,TEAL,True,'Georgia')
txt(45,333,375,'The contribution combines a repeat view, a retake prompt and an operator decision.',18,INK)
row(488,142,425,'Start with one facilities team','Compare the guided method with ordinary photos and a fixed-rate detector.')
row(488,250,425,'Measure the trade-off','Count usable records, retakes, clarification calls and minutes spent reviewing.')
row(488,359,425,'Ask who would fund it','Test interest in setup and training only if the team sees a benefit.')
close('Try the library ramp walkthrough',True)
save('Short_Deck')
