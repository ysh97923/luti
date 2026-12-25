"""Export original Word drawing objects as EMF, rasterize at 288 dpi, preserve object names.

No OCR, ink classifier, inferred geometry, or quality decisions are performed here.
The exported object assets still require individual visual verification.
"""
from pathlib import Path
import hashlib
import io
import json
import math
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from PIL import Image, ImageOps

ROOT=Path(__file__).resolve().parents[2]
WS=ROOT/'workspaces/2A_TR'

PS=r'''
param([string]$JobsFile)
$ErrorActionPreference='Stop'
$jobs=Get-Content -LiteralPath $JobsFile -Raw -Encoding UTF8 | ConvertFrom-Json
$word=New-Object -ComObject Word.Application
$word.Visible=$false
$word.DisplayAlerts=0
$word.Options.Pagination=$false
Add-Type -TypeDefinition 'using System;using System.Runtime.InteropServices;public class WxWordPid{[DllImport("user32.dll")]public static extern uint GetWindowThreadProcessId(IntPtr h,out uint p);}'
[uint32]$wordPid=0
try {
 foreach($job in $jobs){
  Write-Output ('START '+$job.key)
  $doc=$word.Documents.Open($job.src,$false,$true)
  Write-Output ('OPENED '+$job.key)
  if ($doc.ActiveWindow -and $doc.ActiveWindow.Hwnd) {
   [WxWordPid]::GetWindowThreadProcessId([IntPtr]$doc.ActiveWindow.Hwnd,[ref]$wordPid) | Out-Null
   @{pid=$wordPid;started=(Get-Process -Id $wordPid).StartTime.ToUniversalTime().ToString('o')} | ConvertTo-Json | Set-Content -LiteralPath ($JobsFile+'.wordpid.json') -Encoding UTF8
  }
  $assets=@();$errors=@()
  try {
   $shapes=@();foreach($shape in $doc.Shapes){$shapes+=,$shape}
   $index=0
   foreach($shape in $shapes){
    $name=$shape.Name
    if ($job.names -and $job.names -notcontains $name) { continue }
    $index+=1
    Write-Output ('OBJECT '+$index+' '+$name)
    try {
     $shapeId=$shape.ID
     $w=[double]$shape.Width;$h=[double]$shape.Height
     $inline=$shape.ConvertToInlineShape()
     $range=$inline.Range
     $range.ParagraphFormat.Alignment=0
     $range.ParagraphFormat.LeftIndent=0
     $range.ParagraphFormat.RightIndent=0
     $range.ParagraphFormat.FirstLineIndent=0
     $range.ParagraphFormat.SpaceBefore=0
     $range.ParagraphFormat.SpaceAfter=0
     $file=Join-Path $job.out ('object_'+$index+'.emf')
     [byte[]]$bytes=$range.EnhMetaFileBits
     if($bytes.Length -lt 100){throw 'Empty EMF object'}
     [IO.File]::WriteAllBytes($file,$bytes)
     $assets+=@{name=$name;id=$shapeId;file=$file;width_pt=$w;height_pt=$h}
    }catch{$errors+=@{name=$name;error=$_.Exception.Message}}
   }
  }finally{$doc.Close([ref]$false)}
  @{key=$job.key;assets=$assets;errors=$errors} | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $job.out 'emf_manifest.json') -Encoding UTF8
  Write-Output ('DONE '+$job.key+' '+$assets.Count+' objects '+$errors.Count+' unsupported')
 }
}finally{$word.Quit([ref]$false)}
'''


def main():
 cfg=json.loads((ROOT/'books/2A_TR/sources.json').read_text(encoding='utf-8'))
 data=json.loads((WS/'full_book_items.json').read_text(encoding='utf-8'))
 keys={it['_meta']['canonical_source_key'] for it in data['items'] if 'VECTOR_VISUAL_REVIEW_REQUIRED' in it['_meta']['flags']}
 keys.update(p.parent.name for p in (WS/'vector_native').glob('*/assets.json'))
 jobs=[]
 for s in cfg['sources']:
  if s['key'] not in keys:continue
  out=WS/'vector_native'/s['key'];out.mkdir(parents=True,exist_ok=True)
  if not (out/'emf_manifest.json').exists():
   src=(ROOT/cfg['base_dir']/s['path']).resolve()
   with zipfile.ZipFile(src) as archive:
    xml=ET.fromstring(archive.read('word/document.xml'))
   ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','wp':'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'}
   names=[p.attrib['name'] for node in xml.findall('.//w:drawing',ns) for p in node.findall('.//wp:docPr',ns) if p.attrib.get('name')]
   jobs.append({'key':s['key'],'src':str(src),'out':str(out),'names':names})
 (WS/'vector_native').mkdir(exist_ok=True)
 jobfile=WS/'vector_native/jobs.json';jobfile.write_text(json.dumps(jobs,ensure_ascii=False),encoding='utf-8')
 psfile=WS/'vector_native/export.ps1';psfile.write_text(PS,encoding='utf-8-sig')
 if jobs:
  jobs.sort(key=lambda j: (j['key']!='qb_032_QB_2A_Ch06_6_1_E',j['key']!='qb_036_QB_2A_Ch06_mc_E',j['key']))
  for job in jobs:
   one=Path(job['out'])/'export_job.json';one.write_text(json.dumps([job],ensure_ascii=False),encoding='utf-8')
   try:
    subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(psfile),str(one)],check=True,timeout=90)
   except (subprocess.TimeoutExpired,subprocess.CalledProcessError) as exc:
    print('FAILED native object export:',job['key'],type(exc).__name__,flush=True)
    (Path(job['out'])/'export_error.txt').write_text(str(exc),encoding='utf-8')
    pid_file=Path(str(one)+'.wordpid.json')
    if pid_file.exists():
     from datetime import datetime,timezone
     record=json.loads(pid_file.read_text(encoding='utf-8-sig'))
     age=(datetime.now(timezone.utc)-datetime.fromisoformat(record['started'])).total_seconds()
     # Only terminate the newly created, explicitly identified background Word helper.
     if 0<age<130:
      subprocess.run(['taskkill','/PID',str(record['pid']),'/T','/F'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 raw=WS/'docx_draft/raw_media'
 total=0;unsupported=[]
 for key in keys:
  out=WS/'vector_native'/key
  manifest=out/'emf_manifest.json'
  if not manifest.exists():
   unsupported.append({'source':key,'error':'Native vector export failed; original PDF crop required'})
   continue
  exported=json.loads(manifest.read_text(encoding='utf-8-sig'))
  unsupported.extend({'source':key,**e} for e in exported['errors'])
  mapping={}
  previous=json.loads((out/'assets.json').read_text(encoding='utf-8')) if (out/'assets.json').exists() else {}
  from collections import Counter
  names=Counter(record['name'] for record in exported['assets'])
  for record in exported['assets']:
   name=record['name']
   identity=name+'::'+str(record['id']) if names[name]>1 else name
   filename='vector_'+hashlib.md5((key+'::'+identity).encode()).hexdigest()[:18]+'.png'
   target=raw/filename
   if not target.exists() or target.stat().st_mtime<Path(record['file']).stat().st_mtime or previous.get(identity,{}).get('export_revision')!=2:
    with Image.open(record['file']) as im:
     im.load(dpi=288)
     # Exact dimensions come from the original Word object, not image-content inference.
     # Word's EMF includes paragraph baseline leading beyond Shape.Height.
     # Keep its full vertical envelope and a fixed 8pt horizontal safety margin.
     w=max(1,math.ceil(record['width_pt']*4)+32)
     diagram=im.convert('RGB').crop((0,0,min(w,im.width),im.height))
     diagram=ImageOps.expand(diagram,border=12,fill='white')
     diagram.save(target)
   asset={'file':filename,'extent':[round(record['width_pt']*96/72),round(record['height_pt']*96/72)],'origin':'Word original object EMF at 288dpi','export_revision':2,'visual_verified':False}
   if names[name]>1:mapping[identity]=asset
   else:mapping[name]=asset
   total+=1
  (out/'assets.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding='utf-8')
 (WS/'vector_native/unsupported.json').write_text(json.dumps(unsupported,ensure_ascii=False,indent=2),encoding='utf-8')
 print('Native object exports:',total,'unsupported:',len(unsupported),flush=True)


if __name__=='__main__':main()
