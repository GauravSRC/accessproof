"""Render the hand-edited Markdown report into a paginated, editable Word file."""
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_TAB_ALIGNMENT, WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
import re

root=Path('docs')
name='AccessProof_Technical_Report'
pages=(root/(name+'.md')).read_text(encoding='utf8').split('\n---\n')
assert len(pages)==16
doc=Document()
doc.core_properties.title="AccessProof | Technical report"
doc.core_properties.author="Team outlier"
doc.core_properties.last_modified_by="Team outlier"
doc.core_properties.subject="Offline AI for repeatable access inspections"
doc.core_properties.comments=""
sec=doc.sections[0]
sec.page_width=Pt(595)
sec.page_height=Pt(842)
sec.left_margin=sec.right_margin=Pt(50)
sec.top_margin=Pt(60)
sec.bottom_margin=Pt(58)
sec.header_distance=Pt(26)
sec.footer_distance=Pt(27)
ink,teal,muted,light,white="103239","00665D","415C60","DCEEE6","FFFFFF"
normal=doc.styles['Normal']
normal.font.name='Arial'
normal.font.size=Pt(11.5)

def xml(tag,**attrs):
    e=OxmlElement('w:'+tag)
    for k,v in attrs.items():e.set(qn('w:'+k),str(v))
    return e

def span(p,text,size=11.5,color=ink,bold=False,family='Arial'):
    r=p.add_run(text)
    r.bold=bold
    r.font.size=Pt(size)
    r.font.name=family
    r.font.color.rgb=RGBColor.from_string(color)
    return r

def space(p,leading,after=0,before=0):
    f=p.paragraph_format
    f.space_after=Pt(after)
    f.space_before=Pt(before)
    f.line_spacing=Pt(leading)
    f.widow_control=False
    f.keep_with_next=False
    f.keep_together=False
    return p

def label(text,sz,lead,after,col=ink,bold=False,fam="Arial",before=0,head=None):
    p=space(doc.add_paragraph(style=head),lead,after,before)
    span(p,text,sz,col,bold,fam)
    return p

def decorate():
    h=space(sec.header.paragraphs[0],15)
    h.style=doc.styles['Normal']
    h.paragraph_format.tab_stops.add_tab_stop(Pt(495),WD_TAB_ALIGNMENT.RIGHT)
    span(h,"AccessProof",12,teal,True)
    span(h,"\tTECHNICAL REPORT     /     OPEN INNOVATION",9,muted,True)
    f=space(sec.footer.paragraphs[0],15)
    f.style=doc.styles['Normal']
    f.paragraph_format.tab_stops.add_tab_stop(Pt(495),WD_TAB_ALIGNMENT.RIGHT)
    span(f,"outlier     /     iQOO Builders Cup     /     15 December 2026",9,muted,True)
    span(f,"\t",10,teal,True)
    f._p.append(xml('fldSimple',instr='PAGE'))
    for p,k in [(h,'bottom'),(f,'top')]:
        border=xml('pBdr')
        border.append(xml(k,val='single',sz=8,space=5,color='B7D3C7'))
        p._p.get_or_add_pPr().append(border)

def external(title,url):
    p=space(doc.add_paragraph(),14,7)
    e=xml('hyperlink')
    e.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
    r=span(p,title,10.8,teal,True)
    r.underline=True
    e.append(r._r)
    p._p.append(e)

def table(rows):
    rows=[list(map(str.strip,line.strip('|').split('|'))) for line in rows if '---' not in line]
    widths=[145,350] if len(rows[0])==2 else [107,197,191]
    if ix==13:widths=[69,211,215]
    t=doc.add_table(rows=len(rows),cols=len(widths))
    t.autofit=False
    t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for j,v in enumerate(widths):t.columns[j].width=Pt(v)
    for k,row in enumerate(rows):
        for j,value in enumerate(row):
            cell=t.cell(k,j)
            cell.width=Pt(widths[j])
            cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            cell._tc.get_or_add_tcPr().append(xml("shd",fill=ink if not k else ("E1F0E9" if k%2 else "F2F5F2")))
            p=space(cell.paragraphs[0],13.8,5,5)
            span(p,value,10.6,white if not k else ink,not k or not j)
    space(doc.add_paragraph(),4,3)

def pictures(entries):
    p=doc.add_paragraph()
    p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after=Pt(4)
    p.paragraph_format.space_before=Pt(1)
    p.paragraph_format.line_spacing=1.0
    w={1:492,2:241,3:158}[len(entries)]
    if ix==1:w=444
    for j,(caption,path) in enumerate(entries):
        if j:span(p,'  ',11)
        shape=p.add_run().add_picture(str(root/path),width=Pt(w))
        shape._inline.docPr.set('descr',caption)
    label('     /     '.join(x[0] for x in entries),9.5,12.3,10,muted)

def build(blocks):
    for block in blocks:
        lines=block.splitlines()
        if block.startswith('# '):
            label(block[2:],36,43,4,ink,True,"Georgia")
        elif block.startswith('## '):
            if ix>1:
                p=label(f'{ix:02}     /     '+sections[ix-1].upper(),10.5,14,5,teal,True)
                p.paragraph_format.page_break_before=True
            label(block[3:],20 if ix==1 else 25,28 if ix==1 else 33,12,teal if ix==1 else ink,True,"Georgia",head='Heading 1')
        elif block.startswith('### '):
            label(block[4:],14.5,19,5,teal,True,before=5,head='Heading 2')
        elif block.startswith('!['):
            pictures(re.findall(r'!\[(.*?)\]\((.*?)\)',block))
        elif block.startswith('['):
            external(*re.fullmatch(r'\[(.*?)\]\((.*?)\)',block).groups())
        elif block.startswith('|'):
            table(lines)
        elif block.startswith('> '):
            p=label(block[2:],11.5,16,8,ink,True,before=5)
            p.paragraph_format.left_indent=Pt(9)
            p.paragraph_format.right_indent=Pt(9)
            p._p.get_or_add_pPr().append(xml('shd',fill=light))
        elif ix==1 and '•' in block:
            label(block,10.7,14,11,muted,True)
        else:
            for line in lines:
                p=space(doc.add_paragraph(),body_lead,8)
                numbered=re.match(r'^(\d+\. |\- )(.*)',line)
                if numbered:
                    p.paragraph_format.left_indent=Pt(21)
                    p.paragraph_format.first_line_indent=Pt(-21)
                    span(p,numbered[1].replace('-','•')+' ',body_size,teal,True)
                    line=numbered[2]
                for j,part in enumerate(line.split('**')):
                    span(p,part,body_size,ink,j%2==1)
sections=['Opening','Use case','Prior work','Operator workflow','Architecture','Capture','Local model','Human review','Data handling','Synchronisation','Access control','Verification','Study design','Measurement','Operations','References']
decorate()
for ix,chunk in enumerate(pages,1):
    body_size,body_lead=(12,16.6)
    build(chunk.strip().split('\n\n'))
doc.save(root/(name+'.docx'))
print('Wrote',name,'with',len(pages),'sections and',len(doc.inline_shapes),'figures.')
