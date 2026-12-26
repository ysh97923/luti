"""Manual coordinates read on the publisher's source grids."""
import sys
from build_sources import ROOT,BOOK
import pymupdf as fitz
sys.path.insert(0,str(ROOT/'scripts'))
from crop_3x_tool import set_source,smart_crop_3x

BOXES={
    '12A':(25,[156,885,322,1000]),'12B':(25,[497,885,664,1000]),
    '12C':(26,[166,151,337,277]),'12D':(26,[496,153,666,281]),
    '17S':(27,[710,251,893,332]),'17A':(27,[174,333,355,413]),
    '17B':(27,[458,333,636,413]),'17C':(27,[171,420,353,499]),'17D':(27,[457,418,637,498]),
}

def build():
    ws=ROOT/'workspaces'/BOOK
    mod=ws/'term_exam'
    media=ws/'docx_draft/raw_media'
    # Page 25 has its footer painted over the axes. Omit only the footer layer on a temporary copy.
    with fitz.open(mod/'merged_source.pdf') as doc:
        pg=doc[24]
        s=pg.read_contents()
        i=s.index(b'q\rBT\r')
        j=s.index(b'\rQ\r',s.index(b'55.8 790.775 l'))+3
        assert len(pg.get_contents())==1
        doc.update_stream(pg.get_contents()[0],s[:i]+s[j:])
        pdf=mod/'crop_source.pdf'
        doc.save(pdf)
    pages=mod/'crop_pages'
    pages.mkdir(exist_ok=True)
    with fitz.open(pdf) as doc:
        for p in (25,26,27):
            doc[p-1].get_pixmap(matrix=fitz.Matrix(4,4)).save(pages/f'p{p:03}.png')
    set_source(str(pdf),str(pages))
    for k,(page,box) in BOXES.items():
        smart_crop_3x(page,box,str(media/f'paperII_{k}.png'),pad=20,auto_expand=False)
        if page==25:
            from PIL import Image,ImageOps
            fn=media/f'paperII_{k}.png'
            with Image.open(fn) as image:
                padded=ImageOps.expand(image,border=16,fill='white')
            padded.save(fn)

if __name__=='__main__':
    build()

