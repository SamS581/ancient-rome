"""Source-constrained architectural relief candidate, independently testable.

Desgodetz (1682, ETH Library Rar 963) records the local architectural order
dimensions and profile categories. Competing modern macro opening sizes
stay in geometry.py. These profiles are original interpolations constrained
by the historical description, not digitized plate coordinates.
"""
import math
import json

PIED_DU_ROI_M=.32484

def french(feet,inches=0,lines=0):
    return PIED_DU_ROI_M*(feet+inches/12+lines/144)

SOURCE_ORDERS={
 "Tuscan":{"shaft_diameter":french(2,8.75),"monument_arch_width":french(13,7),
           "monument_arch_height":french(22,5.25),"historic_entablature_height":french(6,1.75),
           "historic_column_height":french(26,0,3),"historic_pedestal_height":french(3,2.5)},
 "Ionic":{"shaft_diameter":french(2,8.75),"monument_arch_width":french(13,7),
           "monument_arch_height":french(20,4.5),"historic_entablature_height":french(6,2.5),
           "historic_column_height":french(24,1+2/3),"historic_pedestal_height":french(6,6.25)},
 "Corinthian":{"shaft_diameter":french(2,8.75),"monument_arch_width":french(13,7+1/3),
           "monument_arch_height":french(20,4),"historic_entablature_height":french(6,2.25),
           "historic_column_height":french(24),"historic_pedestal_height":french(6)}
}
D=SOURCE_ORDERS["Tuscan"]["shaft_diameter"]


def shaft(order,z0,z1,cap_h):
    """Monotonic height/radius profile with source diameter and entasis.

    1682 source describes full diameter at base and at 1/3 for the
    first order; upper taper, tiny torus curves and cap fractions are
    inferred. Entire height fits the selected modern macro envelope.
    """
    assert order in SOURCE_ORDERS and z1-z0>5.
    r=D/2
    base_h=.31 if order!="Corinthian" else D/3
    # The third-order source gives a Tuscan-style base approximately one
    # third of column diameter in height. Other heights interpolated.
    base=[(0.,1.30),(.036,1.34),(.082,1.34),(.110,1.27),(.139,1.20),
          (.175,1.12),(.200,1.04),(.225,1.03),(.265,1.02),(base_h,1.0)]
    # Scale the fixed proportions if a slight change in base height is needed.
    base=[(z0+z*base_h/base[-1][0],f*r) for z,f in base]
    body_start=z0+base_h
    body_end=z1-cap_h
    body=[]
    for i in range(1,13):
        t=i/12
        # Preserve base radius to first third on lower order, softly taper.
        if order=="Tuscan":factor=1 if t<=1/3 else 1-.095*((t-1/3)/(2/3))**1.35
        else:factor=1-.085*t**1.2
        body.append((body_start+(body_end-body_start)*t,r*factor))
    cap=[]
    r0=body[-1][1]/r
    # Original interpolation of descriptive historical mouldings.
    # In ground Tuscan order, a reverse cyma below the echinus is explicit.
    if order=="Tuscan":
        pts=[(.035,r0+.016),(.085,r0+.03),(.13,r0+.065),(.17,.98),
             (.24,1.02),(.31,1.015),(.37,1.07),(.44,1.16),
             (.52,1.25),(.61,1.30),(.70,1.34),(.79,1.35),
             (.90,1.33),(1.,1.33)]
    elif order=="Ionic":
        # Echinus with reversed ovolo immediately above, supporting
        # separately modeled only-blocked-out volute masses.
        pts=[(.07,r0+.025),(.14,.98),(.23,1.02),(.33,1.14),
             (.43,1.24),(.54,1.25),(.63,1.24),(.72,1.16),
             (.82,1.16),(.91,1.29),(1.,1.30)]
    else:
        # Tapered bell beneath the two tiers of broadly uncarved leaf forms.
        pts=[(.06,.94),(.14,.97),(.24,1.0),(.35,1.05),(.47,1.10),
             (.60,1.16),(.72,1.23),(.84,1.30),(.93,1.34),(1.,1.34)]
    cap=[(body_end+(z1-body_end)*t,f*r) for t,f in pts]
    return base+body+cap


def cornice(order):
    """Normalized tier-specific fascia/frieze/cornice profile.

    Each pair is (fraction of existing entablature height, forward m
    projection). Three fascias, frieze and true ovolo/round transitions
    are distinct. No invented triglyph or metope. Source descriptions
    constrain the order and type, not the exact values.
    """
    if order=="Tuscan":
        # vertical lower fascias, plain frieze, ovolos, dentil-bearing tier
        return [(0,.052),(.09,.052),(.10,.081),(.19,.081),(.20,.110),(.30,.110),
                (.32,.13),(.33,.145),(.35,.145),(.36,.057),(.57,.057),
                (.59,.09),(.62,.135),(.65,.162),(.67,.15),
                (.69,.19),(.73,.19),(.75,.23),(.77,.25),(.81,.25),
                (.83,.27),(.86,.31),(.89,.335),(.92,.35),(.95,.35),(1.,.38)]
    if order=="Ionic":
        # Desgodetz: upper fascias project more at their lower edges.
        return [(0,.060),(.10,.060),(.11,.105),(.20,.082),(.21,.142),(.30,.115),
                (.33,.15),(.35,.15),(.36,.057),(.57,.057),(.60,.09),
                (.63,.12),(.67,.17),(.71,.20),(.76,.23),(.78,.25),
                (.82,.27),(.85,.315),(.88,.345),(.92,.361),(.96,.36),(1.,.39)]
    if order=="Corinthian":
        # Desgodetz: upper fascias project more at their upper edges,
        # square modillions rather than separate corona/larmier.
        return [(0,.055),(.10,.055),(.11,.079),(.19,.112),(.20,.113),(.29,.145),
                (.31,.145),(.33,.16),(.34,.05),(.57,.05),(.60,.09),
                (.64,.13),(.68,.145),(.74,.145),(.76,.23),(.79,.25),(.82,.27),
                (.85,.325),(.89,.37),(.93,.38),(1.,.41)]
    raise ValueError(order)


def verify():
    out={}
    for order,data in SOURCE_ORDERS.items():
        p=shaft(order,0.,7.2,.72)
        assert all(z1>z0 and r0>0 and r1>0 for (z0,r0),(z1,r1) in zip(p,p[1:]))
        plate=cornice(order)
        assert plate[0][0]==0 and plate[-1][0]==1
        assert all(a[0]<b[0] for a,b in zip(plate,plate[1:]))
        assert max(x for _,x in plate)<.45
        assert all(math.isfinite(v) for pair in p+plate for v in pair)
        out[order]={'published_lengths_m':data,'shaft_profile_points':len(p),
                    'entablature_profile_points':len(plate),
                    'local_shaft_body_diameter_m':D,
                    'absolute_moulding_dimensions_measured':False}
    # Macro dimensions are deliberately preserved, with conflict documented.
    return out

if __name__=="__main__":
    print(json.dumps(verify(),indent=2))
