"""Independent Neronian exposed clay/mortar palette hypothesis.
Only color ramps in existing source-mapped physically extant masonry change.
No ancient measured RGB, exact assignment, light or geometric change.
"""
import cp33_clay as clay
# Seven fired ceramic color families. Linear scene working values, illustrative.
# Red and ochre variants, constrained to avoid exaggerated bright checkerboard.
PALETTES=[
 ((.20,.086,.036),(.46,.234,.111)),
 ((.27,.119,.052),(.53,.286,.135)),
 ((.29,.176,.077),(.55,.371,.170)),
 ((.23,.112,.049),(.48,.269,.126)),
 ((.31,.205,.100),(.57,.403,.211)),
 ((.18,.081,.037),(.43,.214,.101)),
 ((.28,.151,.061),(.51,.324,.148)),
]
# Source red pozzolana in mineral lime, no measured mortar tonality.
MORTAR=((.23,.157,.103),(.41,.313,.226))
def make(name,bundle):
 if name=='brick_core':
  m=clay.make('claud31_brick',bundle,None)
  ramps=[r for r in m.node_tree.nodes if r.type=='VALTORGB'];assert len(ramps)==1
  lo,hi=MORTAR;ramps[0].color_ramp.elements[0].color=(*lo,1);ramps[0].color_ramp.elements[1].color=(*hi,1)
 else:
  i=int(name[-1]);assert 0<=i<7
  m=clay.make('claud31_brick_relief_'+str(i%5),bundle,None)
  ramps=[r for r in m.node_tree.nodes if r.type=='VALTORGB'];assert len(ramps)==3
  lo,hi=PALETTES[i]
  # Existing fine-source grain and broad noise maps unchanged; update both
  # chromatic endpoints while preserving physically scaled rough/bump maps.
  for r,p in zip(ramps[:2],[(lo,hi),(tuple(a+.20*(b-a) for a,b in zip(lo,hi)),tuple(a+.78*(b-a) for a,b in zip(lo,hi)))]):
   for e,rgb in zip(r.color_ramp.elements,p):e.color=(*rgb,1)
 m.name='dol44_'+name
 return m
