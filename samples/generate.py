"""Generate entirely fictional, image-only tables for reproducible OCR checks."""
from pathlib import Path
import pymupdf as pdf

def make(filename, unit="lakhs", swap=False, bad=False, headings=True):
    doc = pdf.open()
    page = doc.new_page(width=590,height=410)
    blue=(.08,.19,.31)
    def write(x,y,s,size=14,bold=False):
        page.insert_text((x,y),s,fontsize=size,fontname="hebo" if bold else "helv",color=blue)
    write(30,43,"Harbour Textiles Ltd.",22,True)
    write(30,74,"Trade payables ageing schedule",16,True)
    if unit:
        write(30,103,"Amounts in "+unit)
    rows=[("Outstanding for","31 Mar 2024","31 Mar 2025"),
          ("Less than 1 year","10.00","20.00"),("1 to 2 years","0.94","15.05"),
          ("2 to 3 years","0.30","1.20"),("More than 3 years","0.10","0.25"),
          ("Total","11.34","36.51" if bad else "36.50")]
    for i,(label,a,b) in enumerate(rows):
        y=149+36*i
        if not i and not headings: continue
        if swap: a,b=b,a
        if i in (0,5): page.draw_rect((20,y-22,570,y+10),color=None,fill=(.90,.94,.96))
        for x,s in [(30,label),(288,a),(442,b)]: write(x,y,s,14,i in (0,5))
    write(30,383,"Fictional data for demonstration only",11)
    out=pdf.open()
    scan=out.new_page(width=590,height=410)
    scan.insert_image(scan.rect,stream=page.get_pixmap(matrix=pdf.Matrix(3,3)).tobytes("png"))
    out.save(Path(__file__).with_name(filename+".pdf"),deflate=True)
    out.close()
    doc.close()

if __name__=="__main__":
    make("supplier-dues")
    make("reversed-crores","crores",True)
    make("missing-unit","")
    make("incorrect-total",bad=True)
    make("missing-heading",headings=False)
