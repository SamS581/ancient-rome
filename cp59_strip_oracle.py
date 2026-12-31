"""Analytic first-hit oracle for every originally frozen CP59 strip sample.

Uses source box extents and tile geometry only, no native audit import.
Geometry, queries and tolerances from original failed candidate unchanged.
"""
import json
from cp59_transverse_front import XW,XC,PAVE_X,YMIN,YMAX,AXES_FRONT,Z
def predict():
 records=[]
 for i in (0,3,6,9):
  for j in (0,7,15,27,36,39):
   x=XW+(i+.5)*1.18;y=YMIN+(j+.5)*.94
   x0=XW+i*1.18;x1=min(PAVE_X,x0+1.18)
   y0=YMIN+j*.94;y1=min(YMAX,y0+.94)
   assert x0+.003<x<x1-.003 and y0+.003<y<y1-.003
   assert XW+.13<x<PAVE_X # no wall plinth or core
   hits=[a for a in AXES_FRONT if XC-.80<=x<=XC+.80 and a-.80<=y<=a+.80]
   assert len(hits)<=1
   name='cp59_white_base_plinth' if hits else 'cp59_white_luni_paving'
   top=Z+.15 if hits else Z
   records.append({'label':f'CP59 source strip tiles {i} {j}','i':i,'j':j,'origin':[x,y,.5],'direction':[0,0,-1],'expected_name':name,'expected_z':top,'tolerance_m':.008,'plinth_axis_m':hits[0] if hits else None,'predicted_legacy_match':not hits})
 return records
if __name__=='__main__':
 r=predict();print(json.dumps({'records':r,'all_count':len(r),'paving_count':sum(x['predicted_legacy_match'] for x in r),'plinth_count':sum(not x['predicted_legacy_match'] for x in r),'legacy_false_labels':[x['label'] for x in r if not x['predicted_legacy_match']]},indent=2))
