"""Preserve DOCX table cells as bordered mathematical tables and part labels."""
import re

LABEL=re.compile(r'^\([a-f]\)$')

def cell_tex(value):
 value=value.replace('\n',' ').replace('\t',' ').strip()
 pieces=re.split(r'(\$(?:\\.|[^$\n])+\$)',value)
 result=[]
 for index,piece in enumerate(pieces):
  if not piece:continue
  if index%2:
   result.append(re.sub(r'(?<!\\)%',r'\\%',piece[1:-1]))
  else:
   escaped=re.sub(r'([{}$&#_%])',r'\\\1',piece)
   result.append(r'\text{'+escaped+'}')
 return ''.join(result) or r'\phantom{000}'

def array(rows):
 columns=max(map(len,rows));body=[]
 for row in rows:
  row=list(row)+['']*(columns-len(row))
  body.append(' & '.join(cell_tex(cell) for cell in row))
 return '$$\\begin{array}{|'+'c|'*columns+'}\\hline '+' \\\\ \\hline '.join(body)+' \\\\ \\hline\\end{array}$$'

def table_text(source_rows):
 rows=[list(row) for row in source_rows]
 if not rows:return ''
 columns=max(map(len,rows));rows=[row+['']*(columns-len(row)) for row in rows]
 # Empty layout columns do not carry data. Keep every nonempty column unchanged.
 keep=[i for i in range(columns) if any(row[i].strip() for row in rows)]
 rows=[[row[i] for i in keep] for row in rows]
 if not keep:return array([[''] for _ in rows])
 labels=[row[0].strip() for row in rows]
 if LABEL.fullmatch(labels[0]) and all(not label for label in labels[1:]):
  prefix=[]
  # Word uses separate layout columns for (b) and (i); neither is table data.
  while rows[0] and re.fullmatch(r'\((?:[a-f]|i{1,3}|iv|v|vi{1,3}|ix)\)',rows[0][0].strip()) and all(not row[0].strip() for row in rows[1:]):
   prefix.append(rows[0][0].strip());rows=[row[1:] for row in rows]
  return '\t'.join(prefix)+'\n'+array(rows)
 if not labels[0] and len(rows)>1 and all(LABEL.fullmatch(label) for label in labels[1:]):
  return '\n'.join(label+'\n'+array([rows[0][1:],row[1:]]) for label,row in zip(labels[1:],rows[1:]))
 return array(rows)
