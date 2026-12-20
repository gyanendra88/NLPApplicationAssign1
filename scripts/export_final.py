"""Render every code, markdown, stream and PNG payload in the executed notebook."""
import base64
import sys
import textwrap
import nbformat
import pymupdf as pdf
from nist_qa.config import ROOT,check,guard

guard()
folder=ROOT/"submission"/sys.argv[1]
book=nbformat.read(folder/"NLP_Assignment1_PS1.ipynb",4)
nbformat.validate(book)
doc=pdf.open()
fonts=dict(body="/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf",
    strong="/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
    mono="/usr/share/fonts/dejavu-sans-mono-fonts/DejaVuSansMono.ttf")
faces={k:pdf.Font(fontfile=v) for k,v in fonts.items()}
navy=(.07,.16,.24)
green=(.02,.37,.34)
gray=(.22,.28,.34)
page=None
y=0
label="Overview"


def draw(x,y,s,font="body",size=10,color=navy):
    page.insert_text((x,y),s,fontname=font,fontsize=size,color=color)


def fresh(w=770,h=995):
    global page,y
    page=doc.new_page(width=w,height=h)
    for k,v in fonts.items():
        page.insert_font(fontname=k,fontfile=v)
    draw(38,30,"GROUP5    /    NLP APPLICATIONS     •     PS1", "strong",9,green)
    draw(w-134,30,f"REMOTE LAB   /   {len(doc):02}","strong",9,green)
    page.draw_line((38,41),(w-38,41),color=green)
    draw(38,h-19,label,"body",9,gray)
    y=66


def block(text,font,size,color):
    global y
    for line in text.expandtabs(4).splitlines():
        width=int(690/(size*.603)) if font=="mono" else int(690/(size*.56))
        while True:
            lines=textwrap.wrap(line,width,replace_whitespace=False,drop_whitespace=False,break_on_hyphens=False) or [""]
            if all(faces[font].text_length(s,fontsize=size)<=693 for s in lines):
                break
            width-=2
        for s in lines:
            if y>952:
                fresh()
            draw(38,y,s,font,size,color)
            y+=size*1.38
    y+=7


fresh()
images=0
for c in book.cells:
    if c.cell_type=="markdown":
        for line in c.source.splitlines():
            if line.startswith("#"):
                label=line.lstrip("# ")
                if line.startswith("## ") and y>110:
                    fresh()
                elif y>850:
                    fresh()
                block(label,"strong",17 if line.startswith("###") else 20,green)
            elif line.strip():
                block(line,"body",12,navy)
        continue
    check(c.execution_count is not None,"Unexecuted code")
    if y>840:
        fresh()
    block(f"IN [{c.execution_count}]","strong",10,green)
    block(c.source,"mono",10,navy)
    caption=""
    for o in c.outputs:
        if o.output_type=="stream":
            if o.text.strip().endswith(".png"):
                caption=o.text.strip()
            else:
                block(o.text,"mono",9.7,gray)
        elif o.output_type=="display_data" and "image/png" in o.data:
            images+=1
            fresh(1150,760)
            draw(38,57,caption or "Matched comparison","strong",10,green)
            page.insert_image(pdf.Rect(25,62,1125,718),stream=base64.b64decode(o.data["image/png"]))
            y=990
        else:
            raise ValueError(o.output_type)
check(images==1+len(list(ROOT.glob("evidence/task*/*.png"))),"Missing screenshots or chart")
doc.subset_fonts()
doc.save(folder/"group5.pdf",garbage=4,deflate=True)
print(len(doc),"pages",images,"images")
