"""Independent worked geometry/flow values and diagnostic validity boundaries."""

import unittest

from tools.diagnostic_exports import _close, parse_diagnostics, measure_diagnostics, transition_windows


def real(value):
    mantissa, exponent = f'{value:.16E}'.split('E')
    return f'{mantissa}E{int(exponent):+04d}'


def record(name, *values):
    return name+' '+' '.join(real(value) for value in values)


def fixture(ready=True, converged=True):
    lines=['XFOIL_DIAGNOSTICS 1','COUNTS 3 3 3',
           'FLAGS '+('T T T T T T T T' if converged else 'T T T T T F F F') if ready
           else 'FLAGS F T T F F F F F',
           record('GEOMETRY',1,2,4,6,5,1,5), record('REQUESTED',1e6,0,9,9,1,1)]
    for i,s,x,y,xp in ((1,0,4,6,1),(2,5,1,2,0),(3,10,4,6,1)):
        lines.append(f'PANEL {i} '+' '.join(real(v) for v in (s,x,y,xp,0)))
    for i,s,x,y,xp in ((1,10,4,6,1),(2,12,5.2,7.6,1.4),(3,15,7,10,2)):
        lines.append(f'WAKE {i} '+' '.join(real(v) for v in (s,x,y,xp,0)))
    if ready:
        lines += [record('SOLVED',4,1e6,0,1,.4), record('RESIDUAL',1e-6 if converged else .8,.001,.5)]
    if converged:
        lines += ['BL_COUNTS 3 5 3 2 2 4',record('COEFFICIENTS',.7,.01,.002,-.05,.05,.5),
                  'SFLOW 1 1 3 '+ ' '.join(real(v) for v in (2,.04,.02,.001,-3)),
                  'SFLOW 2 1 2 '+ ' '.join(real(v) for v in (1,.03,.01,.0005,0)),
                  'SFLOW 3 2 2 '+ ' '.join(real(v) for v in (-1.5,.05,.01,-.00025,-1.25))]
        for i,ue,ds in ((1,.95,.02),(2,.96,.018),(3,.97,.016)):
            lines.append(f'WFLOW {i} {i+2} '+' '.join(real(v) for v in (ue,ds,.01)))
    return '\n'.join(lines+['END',''])


class DiagnosticExportsTests(unittest.TestCase):
    def test_nonfinite_derived_values_and_zero_theta_are_unknown(self):
        data=parse_diagnostics(fixture())
        data['sflow'][0]['gam']=1e200
        data['sflow'][1]['theta']=0
        measured=measure_diagnostics(data)
        self.assertIsNone(measured['surface_flow'][0]['cp_identity_residual'])
        self.assertFalse(measured['cp_identity_check'])
        self.assertIsNone(measured['surface_flow'][1]['H'])
        self.assertIsNone(measured['surface_flow'][1]['Hk'])

    def test_nonfinite_checks_and_impossible_flow_correspondence_are_rejected(self):
        self.assertFalse(_close(float('inf'),float('inf')))
        self.assertFalse(_close(1,float('inf'),float('inf')))
        for text in (fixture().replace('WFLOW 1 3 ','WFLOW 1 -1 '),
                     fixture().replace('SFLOW 1 1 3 ','SFLOW 1 2 3 '),
                     fixture(converged=False).replace('FLAGS T T ','FLAGS T F ')):
            with self.subTest(text=text[:50]),self.assertRaises(ValueError):
                parse_diagnostics(text)

    def test_posttransition_window_excludes_upstream_nodes_at_the_same_projection(self):
        rows=[{'index':i,'side':1,'ibl':ibl,'x_over_chord':x,'ue':u,'Hk':h}
              for i,ibl,x,u,h in ((9,2,.06,8,5),(8,3,.07,10,4),(7,4,.2,1.5,2.5),
                                  (6,5,.06,1.6,2.3),(5,6,.07,1.7,2.2))]
        windows=transition_windows(rows,{'top_xtr':.05,'bot_xtr':.5},
                                   {'itrans_top':5,'itrans_bottom':2,'te_top':6,'te_bottom':2})
        upper=windows['upper']
        self.assertEqual(upper['nodes'],2)
        self.assertAlmostEqual(upper['max_velocity_step'],.1)
        self.assertEqual(upper['velocity_step_indices'],[6,5])
        self.assertEqual(upper['transition_ibl'],5)

    def test_rotated_three_four_five_chord_and_primitive_flow_values(self):
        parsed=parse_diagnostics(fixture())
        measured=measure_diagnostics(parsed)
        self.assertEqual(parsed['geometry']['chord'],5)
        self.assertEqual(measured['wake']['requested_span'],5)
        self.assertEqual(measured['wake']['measured_span'],5)
        self.assertEqual(measured['wake']['span_residual'],0)
        first=measured['surface_flow'][0]
        self.assertEqual(first['ue'],2)
        self.assertEqual(first['cf'],.002)
        self.assertEqual(first['H'],2)
        self.assertEqual(first['Hk'],2)
        self.assertEqual(first['x_over_chord'],1)
        self.assertAlmostEqual(measured['surface_flow'][2]['cf'],-.0005)
        self.assertIsNone(measured['numerical_error_bound'])

    def test_offchord_rotated_projection_has_the_worked_transverse_sign(self):
        # LE(1,2), TE(4,6): (3,4) tangent, (-4,3) normal, chord=5.
        # P(2.5,2.75) gives tangent distance1.5 and normal distance-0.75.
        old = 'PANEL 2 '+ ' '.join(real(v) for v in (5,1,2,0,0))
        new = 'PANEL 2 '+ ' '.join(real(v) for v in (5,2.5,2.75,.3,-.15))
        text = fixture().replace(old,new)
        self.assertNotEqual(text,fixture())
        parsed = parse_diagnostics(text)
        self.assertAlmostEqual(parsed['panels'][1]['x_over_chord'],.3)
        self.assertAlmostEqual(parsed['panels'][1]['y_over_chord'],-.15)
        wrong_sign = new.replace(real(-.15),real(.15))
        with self.assertRaisesRegex(ValueError,'projection'):
            parse_diagnostics(text.replace(new,wrong_sign))

    def test_current_call_provenance_controls_coefficients_and_flow(self):
        before=parse_diagnostics(fixture(ready=False,converged=False))
        self.assertIsNone(before['coefficients'])
        self.assertIsNone(before['residual'])
        after=parse_diagnostics(fixture(converged=False))
        self.assertIsNone(after['coefficients'])
        self.assertEqual(after['residual']['rms'],.8)
        bad=fixture(ready=False,converged=False).replace('END',record('COEFFICIENTS',.7,.01,.002,-.05,.05,.5)+'\nEND')
        with self.assertRaisesRegex(ValueError,'provenance|unavailable'):
            parse_diagnostics(bad)

    def test_projection_count_duplicates_and_nonfinite_geometry_are_rejected(self):
        examples=[fixture().replace('COUNTS 3 3 3','COUNTS 4 3 3'),
                  fixture().replace('PANEL 2 ','PANEL 1 '),
                  fixture().replace(record('GEOMETRY',1,2,4,6,5,1,5),record('GEOMETRY',1,2,4,6,6,1,6)),
                  fixture().replace(record('GEOMETRY',1,2,4,6,5,1,5),'GEOMETRY NaN '+' '.join(real(v) for v in (2,4,6,5,1,5))),
                  fixture().replace('END','UNKNOWN\nEND')]
        for text in examples:
            with self.subTest(text=text[:60]),self.assertRaises(ValueError):
                parse_diagnostics(text)

    def test_unconverged_nonfinite_residual_stays_unknown_and_never_a_coefficient(self):
        text=fixture(converged=False).replace(record('RESIDUAL',.8,.001,.5),'RESIDUAL NaN '+real(.001)+' '+real(.5))
        data=parse_diagnostics(text)
        self.assertIsNone(data['residual']['rms'])
        self.assertFalse(data['residual']['finite'])
        self.assertIsNone(data['coefficients'])

    def test_transition_window_uses_original_projected_adjacent_pairs(self):
        rows=[{'index':i,'side':1,'ibl':i+1,'x_over_chord':x,'ue':u,'Hk':h}
              for i,x,u,h in ((1,.06,1.5,2.4),(2,.07,1.6,2.2),(3,.2,9,9),(4,.06,5,5))]
        windows=transition_windows(rows,{'top_xtr':.05,'bot_xtr':.5},
                                   {'itrans_top':2,'itrans_bottom':2,'te_top':5,'te_bottom':2})
        upper=windows['upper']
        self.assertEqual(upper['nodes'],3)
        self.assertAlmostEqual(upper['max_velocity_step'],.1)
        self.assertAlmostEqual(upper['max_hk_drop'],.2)
        self.assertEqual(upper['velocity_step_indices'],[1,2])
        self.assertEqual(windows['coordinate_system'],'operative fitted chord projection')
        self.assertIsNone(windows['lower']['max_velocity_step'])


if __name__=='__main__':
    unittest.main()
