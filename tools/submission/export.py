"""Use the installed desktop renderers for read-only export and visual QA."""
from pathlib import Path
import sys
from win32com.client import DispatchEx
import pymupdf as pdf
D=Path("docs").resolve()
P=D/"presentation"
QA=Path('.local/render')
QA.mkdir(parents=True,exist_ok=True)

def render(file,prefix,expected):
    with pdf.open(file) as doc:
        print(file.name,len(doc),'pages',sum(len(p.get_links()) for p in doc),'links')
        for i,page in enumerate(doc,1):
            page.get_pixmap(matrix=pdf.Matrix(1.6,1.6)).save(QA/f'{prefix}{i:02}.png')
        if prefix=='L':
            # Crop our editable technical figures to use in the report.
            for n,name,crop in [(6,'pipeline',(34,139,925,414)),(9,'architecture',(34,126,925,457)),
                    (10,'retry',(34,140,925,335)),(7,'selection',(34,176,925,322)),
                    (12,'allocation',(34,170,925,274))]:
                doc[n-1].get_pixmap(matrix=pdf.Matrix(2,2),clip=pdf.Rect(*crop)).save(P/'media'/f'{name}.png')
        if len(doc)!=expected:print('Review pagination.')

if 'slides' in sys.argv:
    app=DispatchEx("PowerPoint.Application")
    try:
        for stem,prefix,count in [('Final_Presentation','L',14),('Short_Deck','S',6)]:
            src=P/('AccessProof_'+stem+'.pptx')
            dst=src.with_suffix('.pdf')
            slides=app.Presentations.Open(str(src),True,False,False)
            try:
                assert slides.Slides.Count==count
                slides.SaveAs(str(dst),32)
            finally:
                slides.Close()
            render(dst,prefix,count)
    finally:
        if app.Presentations.Count==0:app.Quit()
if 'report' in sys.argv:
    app=DispatchEx("Word.Application")
    try:
        app.Visible=False
        app.DisplayAlerts=0
        src=D/'AccessProof_Technical_Report.docx'
        dst=src.with_suffix('.pdf')
        doc=app.Documents.Open(str(src),False,True,False)
        try:
            doc.ExportAsFixedFormat(str(dst),17,False,0,0,1,18,0,True,True,1,True)
        finally:
            doc.Close(0)
        render(dst,'R',16)
    finally:
        app.Quit(0)
