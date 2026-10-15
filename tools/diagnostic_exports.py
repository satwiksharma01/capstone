"""Read optional binary64 diagnostics; mathematical checks do not bound solver error."""

import math
import re
import sys
from decimal import Decimal


REAL = re.compile(r'^[+-]?\d\.\d{16}E([+-]\d{3})$')
META = {'GEOMETRY': ('xle','yle','xte','yte','chord','wake_length','target_span'),
        'REQUESTED': ('reynolds','mach','ncrit_top','ncrit_bottom','xtr_top','xtr_bottom'),
        'SOLVED': ('alpha_deg','reynolds','mach','qinf','gamm1'),
        'RESIDUAL': ('rms','maximum','relaxation'),
        'COEFFICIENTS': ('CL','CD','CDp','CM','top_xtr','bot_xtr')}
ARRAYS = {'PANEL': (1,('s','x','y','x_over_chord','y_over_chord')),
          'WAKE': (1,('s','x','y','x_over_chord','y_over_chord')),
          'SFLOW': (3,('gam','dstar','theta','tau','cp')),
          'WFLOW': (2,('uedg','dstar','theta'))}
FLAGS = ('ready','viscous','wake','pointers','initialized','raw_converged','converged','flow_available')


def _values(tokens, unknown=False):
    values, radii = [], []
    for token in tokens:
        match=REAL.fullmatch(token)
        if not match:
            if unknown and token.lower() in ('nan','infinity','-infinity','inf','-inf'):
                values.append(None)
                radii.append(None)
                continue
            raise ValueError('Unexpected diagnostic precision or nonfinite value.')
        value=float(token)
        if not math.isfinite(value):
            raise ValueError('Nonfinite diagnostic value.')
        values.append(value)
        radii.append(str(Decimal('.5').scaleb(int(match.group(1))-16)))
    return values,radii


def _close(a,b,scale=1):
    # Conservative operation/conditioning allowance for binary64 arithmetic only.
    if not all(math.isfinite(value) for value in (a,b,scale)):
        return False
    return abs(a-b)<=32*sys.float_info.epsilon*max(1,abs(a),abs(b),scale)


def parse_diagnostics(text):
    lines=[line.split() for line in text.splitlines() if line.strip() and not line.lstrip().startswith('#')]
    if not lines or lines[0]!=['XFOIL_DIAGNOSTICS','1'] or lines[-1]!=['END']:
        raise ValueError('Unrecognized diagnostic header or missing END.')
    meta, arrays, missing, rounding = {},{key:[] for key in ARRAYS},{'SFLOW':[],'WFLOW':[]},{}
    flags=None
    counts=None
    bl_counts=None
    for fields in lines[1:-1]:
        name,tokens=fields[0],fields[1:]
        if name=='COUNTS' and counts is None and len(tokens)==3:
            counts=tuple(int(value) for value in tokens)
        elif name=='FLAGS' and flags is None and len(tokens)==8 and all(v in ('T','F') for v in tokens):
            flags=dict(zip(FLAGS,(value=='T' for value in tokens)))
        elif name=='BL_COUNTS' and bl_counts is None and len(tokens)==6:
            bl_counts=dict(zip(('nbl_top','nbl_bottom','te_top','te_bottom','itrans_top','itrans_bottom'),
                               (int(value) for value in tokens)))
        elif name in META and name not in meta and len(tokens)==len(META[name]):
            values,radii=_values(tokens,unknown=name=='RESIDUAL')
            meta[name]=dict(zip(META[name],values))
            rounding[name]=radii
            if name=='RESIDUAL':
                meta[name].update(raw_tokens=tokens,finite=all(value is not None for value in values))
        elif name in ARRAYS:
            integers,columns=ARRAYS[name]
            if len(tokens)!=integers+len(columns):
                raise ValueError('Unexpected diagnostic array columns.')
            indices=[int(value) for value in tokens[:integers]]
            values,radii=_values(tokens[integers:])
            rounding[name]=[str(max(Decimal(a),Decimal(b))) for a,b in zip(rounding.get(name,radii),radii)]
            row={'index':indices[0],**dict(zip(columns,values))}
            if name=='SFLOW':
                row.update(side=indices[1],ibl=indices[2])
            elif name=='WFLOW':
                row['ibl']=indices[1]
            arrays[name].append(row)
        elif name in ('SFLOW_MISSING','WFLOW_MISSING'):
            key=name.split('_')[0]
            if len(tokens)!=(3 if key=='SFLOW' else 2):
                raise ValueError('Malformed unavailable-flow record.')
            missing[key].append([int(value) for value in tokens])
        else:
            raise ValueError(f'Unknown or duplicate diagnostic record: {name}')
    if flags is None or counts is None or not {'GEOMETRY','REQUESTED'}<=meta.keys():
        raise ValueError('Missing diagnostic metadata.')
    n,nw,requested=counts
    if not 1<=n<=1600 or not 0<=nw<=512 or requested not in (0,*range(3,513)):
        raise ValueError('Unexpected diagnostic capacity or requested wake count.')
    for name,count in (('PANEL',n),('WAKE',nw)):
        if [row['index'] for row in arrays[name]]!=list(range(1,count+1)):
            raise ValueError('Diagnostic node count/order/identity mismatch.')
        if any(b['s']<=a['s'] for a,b in zip(arrays[name],arrays[name][1:])):
            raise ValueError('Diagnostic arclength must increase within each array.')
    if bool(nw)!=flags['wake']:
        raise ValueError('Wake availability/count mismatch.')
    if nw and arrays['WAKE'][0]['s']!=arrays['PANEL'][-1]['s']:
        raise ValueError('First wake arclength must equal final surface arclength.')
    g=meta['GEOMETRY']
    cx,cy=g['xte']-g['xle'],g['yte']-g['yle']
    c2=cx*cx+cy*cy
    if g['chord']<=0 or c2<=0 or not _close(g['chord'],math.sqrt(c2)) or not _close(g['target_span'],g['chord']*g['wake_length']):
        raise ValueError('Inconsistent fitted chord or requested wake span.')
    for row in arrays['PANEL']+arrays['WAKE']:
        dx,dy=row['x']-g['xle'],row['y']-g['yle']
        xp,yp=(dx*cx+dy*cy)/c2,(dy*cx-dx*cy)/c2
        scale=max(abs(dx),abs(dy))/g['chord']
        if not _close(xp,row['x_over_chord'],scale) or not _close(yp,row['y_over_chord'],scale):
            raise ValueError('Diagnostic fitted-chord projection mismatch.')
    if flags['ready']!=({'SOLVED','RESIDUAL'}<=meta.keys()):
        raise ValueError('Current-call provenance and solved metadata mismatch.')
    if flags['ready'] and not flags['viscous']:
        raise ValueError('Current viscous ALFA provenance is required.')
    if not flags['ready'] and any(key in meta for key in ('SOLVED','RESIDUAL','COEFFICIENTS')):
        raise ValueError('Unavailable state exported without current-call provenance.')
    if flags['converged']:
        residual=meta.get('RESIDUAL',{})
        if not (flags['ready'] and flags['viscous'] and flags['raw_converged'] and residual.get('finite')
                and 0<=residual['rms']<1e-4 and 'COEFFICIENTS' in meta):
            raise ValueError('Invalid current converged-state provenance.')
    elif 'COEFFICIENTS' in meta:
        raise ValueError('Unavailable coefficients exported without convergence provenance.')
    if flags['flow_available']:
        solved=meta.get('SOLVED',{})
        if not (flags['converged'] and flags['pointers'] and flags['initialized']
                and solved.get('mach')==0 and solved.get('qinf',0)>0):
            raise ValueError('Invalid Mach0 flow-state provenance.')
        if bl_counts is None:
            raise ValueError('Missing current BL correspondence counts.')
        if (bl_counts['nbl_top']!=bl_counts['te_top'] or
                bl_counts['nbl_bottom']!=bl_counts['te_bottom']+nw or
                bl_counts['te_top']+bl_counts['te_bottom']!=n+2):
            raise ValueError('Inconsistent surface/wake BL partition.')
        for side in ('top','bottom'):
            if not (2<=bl_counts['te_'+side]<=bl_counts['nbl_'+side]<=2118
                    and 2<=bl_counts['itrans_'+side]<=bl_counts['te_'+side]+2):
                raise ValueError('Invalid current BL transition/partition bounds.')
        for name,count in (('SFLOW',n),('WFLOW',nw)):
            indices=[row['index'] for row in arrays[name]]+[row[0] for row in missing[name]]
            if sorted(indices)!=list(range(1,count+1)):
                raise ValueError('Missing/duplicate flow identities, including explicit omissions.')
        for row in arrays['SFLOW']:
            side='top' if row['gam']>=0 else 'bottom'
            expected=bl_counts['te_top']-row['index']+1 if side=='top' else bl_counts['te_bottom']+row['index']-n
            if row['side']!=(1 if side=='top' else 2) or not 2<=row['ibl']<=bl_counts['te_'+side] or row['ibl']!=expected:
                raise ValueError('Invalid surface BL correspondence.')
        if any(row['ibl']!=bl_counts['te_bottom']+row['index'] or not 2<=row['ibl']<=2118 for row in arrays['WFLOW']):
            raise ValueError('Invalid wake BL correspondence.')
    elif bl_counts is not None or any(arrays[name] or missing[name] for name in ('SFLOW','WFLOW')):
        raise ValueError('Unavailable flow exported without provenance.')
    return {'counts':{'surface':n,'wake':nw,'requested_wake':requested},'flags':flags,
            'geometry':g,'requested':meta['REQUESTED'],'solved':meta.get('SOLVED'),
            'residual':meta.get('RESIDUAL'),'coefficients':meta.get('COEFFICIENTS'),
            'panels':arrays['PANEL'],'wake':arrays['WAKE'],'sflow':arrays['SFLOW'],'wflow':arrays['WFLOW'],
            'missing_flow':missing,'metadata_print_rounding_radii':{key:value for key,value in rounding.items() if key in META},
            'array_max_print_rounding_radii':{key:value for key,value in rounding.items() if key in ARRAYS},
            'bl_counts':bl_counts,
            'floating_check_tolerance':'32u scaled operation/conditioning allowance; no solver-error bound.'}


def transition_windows(rows,coefficients,bl_counts):
    result={'coordinate_system':'operative fitted chord projection','width_chords':.03,
            'membership':'Strict computed chord-band bounds with both nodes at/after current ITRAN; boundary arithmetic/rounding remains separate.'}
    for name,side,key in (('upper',1,'top_xtr'),('lower',2,'bot_xtr')):
        start=coefficients[key]
        label='top' if side==1 else 'bottom'
        itrans,te=bl_counts['itrans_'+label],bl_counts['te_'+label]
        ordered=sorted((row for row in rows if row['side']==side and itrans<=row['ibl']<=te),key=lambda row:row['ibl'])
        selected=[row for row in ordered if start<=row['x_over_chord']<=start+.03]
        pairs=[(a,b) for a,b in zip(ordered,ordered[1:]) if b['ibl']==a['ibl']+1
               and abs(a['index']-b['index'])==1
               and all(start<=r['x_over_chord']<=start+.03 for r in (a,b))]
        velocity_pairs=[pair for pair in pairs if all(row['ue'] is not None for row in pair)]
        velocity=max(velocity_pairs,key=lambda p:abs(abs(p[1]['ue'])-abs(p[0]['ue']))) if velocity_pairs else None
        shape=[p for p in pairs if all(r['Hk'] is not None for r in p)]
        drop=max(shape,key=lambda p:p[0]['Hk']-p[1]['Hk']) if shape else None
        result[name]={'transition_x_over_chord':start,'transition_ibl':itrans,'trailing_edge_ibl':te,
                      'range':[start,start+.03],'nodes':len(selected),
                      'max_velocity_step':abs(abs(velocity[1]['ue'])-abs(velocity[0]['ue'])) if velocity else None,
                      'velocity_step_indices':[r['index'] for r in velocity] if velocity else None,
                      'max_hk_drop':drop[0]['Hk']-drop[1]['Hk'] if drop else None,
                      'hk_drop_indices':[r['index'] for r in drop] if drop else None}
    return result


def measure_diagnostics(data):
    surface=[]
    solved=data['solved']
    by_index={row['index']:row for row in data['panels']}
    for primitive in data['sflow']:
        row=primitive|by_index[primitive['index']]
        q=solved['qinf']
        finite=lambda value:value if value is not None and math.isfinite(value) else None
        shape=finite(row['dstar']/row['theta']) if row['theta']>0 else None
        dynamic=.5*q*q
        row.update(ue=finite(row['gam']/q),cf=finite(row['tau']/dynamic) if dynamic>0 else None,H=shape,Hk=shape)
        speed_squared=row['ue']*row['ue'] if row['ue'] is not None else math.inf
        expected=finite(1-speed_squared)
        row['cp_identity_residual']=finite(row['cp']-expected) if expected is not None else None
        row['cp_identity_within_floating_allowance']=_close(row['cp'],1-speed_squared,speed_squared)
        surface.append(row)
    wake=data['wake']
    span=wake[-1]['s']-wake[0]['s'] if len(wake)>=2 else None
    target=data['geometry']['target_span']
    return {'surface_flow':surface,
            'wake':{'requested_span':target,'measured_span':span,
                    'span_residual':span-target if span is not None else None,
                    'first_spacing_s':wake[1]['s']-wake[0]['s'] if len(wake)>=2 else None,
                    'endpoint':wake[-1] if wake else None},
            'transition_windows':transition_windows(surface,data['coefficients'],data['bl_counts']) if data['flags']['flow_available'] else None,
            'cp_identity_check':all(row['cp_identity_within_floating_allowance'] for row in surface) if surface else None,
            'shape_interpretation':'H=Dstar/Theta for positive Theta; at Mach0 Hk=H. Otherwise unavailable.',
            'numerical_error_bound':None}
