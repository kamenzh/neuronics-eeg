#!/usr/bin/env python3
"""A0.8 RC2 source-bound engineering screens. No hardware data are generated here."""
from itertools import product
from math import exp, log, sqrt
import hashlib
import json
from a08_common import A08, catalog, design, fitted

out = A08 / 'validation' / 'limits-a08.json'
pins = {x['ref']: x for x in design()['parts']}
buy = {r:g for g in catalog()['groups'] for r in g['references']}

def check(condition, message):
    if not condition:
        raise ValueError(message)

def val(r):
    v = buy[r]['value'].split()[0]
    suffix = next(k for k in ('nF','pF','uF','k','M','R') if v.endswith(k))
    return float(v[:-len(suffix)])*dict(k=1e3,M=1e6,R=1,nF=.001,pF=1e-6,uF=1)[suffix]

def extent(x):
    xs = list(x)
    return [min(xs),max(xs)]

def bracket(m, t):
    return [m*(1-t), m*(1+t)]

def trip(upper, lower, feedback, vpg, ref_frac, offset_v, r_frac=.001625, rf_frac=.015):
    # Open-drain PG pull-up drives positive feedback on both inputs.
    return extent((v+os)*(1+u/l+u/f) - pg*u/f for u,l,f,pg,v,os in product(
        bracket(val(upper),r_frac),bracket(val(lower),r_frac),bracket(val(feedback),rf_frac),
        vpg,bracket(1.25,ref_frac),[-offset_v,+offset_v]))

def thresholds(ref_frac, os):
    return {s: {k:trip(*refs,pg,ref_frac,os) for k,pg in
                  [('release',(0,.30)), ('assert',(2.95,3.376))]}
            for s,refs in [('AVDD',('R102','R103','R104')),('DVDD',('R127','R128','R129'))]}

def pack():
    # R99 and R100 in ohms. 25 nA can raise or lower the threshold.
    return {k:extent(x*(1+u/l)*h + i*u for x,u,l,h,i in product(bracket(.405,.02),
                 bracket(val('R99'),.001625),bracket(val('R100'),.001625),hs,(-25e-9,25e-9)))
            for k,hs in [('fall',[1]),('release',[1,1.03])]}

def rail_caps(s):
    return {rail:sum(val(r) for r,p in pins.items() if r.startswith('C') and
                  fitted(p['variant'],s) and rail in p['nets'].values())
            for rail in ('AVDD_5V','DVDD_3V3','VREFP','U2_VIN','U3_VIN','DUMP_HOLD')}

def collapse(mv_per_us, capacitance_uf, delay_us, tail_ma=0.0, start=4.78):
    # VREFP initially 4.55 V, voltage step on gate after delay. Post-gate exponential
    # toward I_tail * R. Max relative lift on a piecewise-linear fall is at a corner
    # of each interval (a convex function). D17 is deliberately given no credit.
    r=val('R116')*1.05+.1
    end=start*1000/mv_per_us
    tau=r*capacitance_uf
    target=r*tail_ma*.001
    def lift(t):
        return target+(4.55-target)*exp(-max(0,t-delay_us)/tau)-max(0,start-t*mv_per_us*.001)
    peak=max(lift(0),lift(delay_us),lift(end))
    return dict(mv_per_us=mv_per_us,cap_uf=capacitance_uf,delay_us=delay_us,tail_ma=tail_ma,
                peak_ref_minus_avdd_v=peak,within_screen=peak<=.25)

def model():
    expected={'U13':'TLV9022DDFR','U18':'TLV803EA30DBZR','U19':'REF3312AIDBZT',
              'U21':'SN74LVC1G97DBVR','U15':'SN74AUP1G125DBVR','U14':'74LVC541APW-Q100J',
              'U10':'TPS3808G01DBVR','U11':'OPA388IDBVT','U22':'SN74LVC1G17DBVR',
              'U1':'ADS1299-6PAG','U17':'ADG4612BRUZ','U9':'TPS3702CX50DDCR',
              'U2':'TPS7A2450DBVR','U3':'TPS7A2433DBVR','Q1':'AO3400A','Q2':'AO3400A'}
    for r,code in expected.items():
        check(buy[r]['mpn']==code, f'{r} different MPN, review assumptions')
    for r,ohm in {'R96':680,'R97':10000,'R99':140000,'R100':10000,'R115':2200,'R116':10,
                  'R102':14300,'R103':4990,'R104':4.7e6,'R127':7500,'R128':4990,'R129':4.7e6,
                  'R86':2700,'R87':10000,'R118':36000,'R37':36000,'R54':1000,'R82':1000}.items():
        check(val(r)==ohm, r+' model mismatch')
    check(pins['U18']['nets']=={'1':'GND','2':'PG_LOCAL','3':'DVDD_3V3'},'U18 reversed')
    raw=thresholds(.0015+.000030*165+.000050*4.05+.000050*.1, .002+1.26*10**(-50/20)+.00032)
    sel=thresholds(.0045,.003)
    # Fixed version over temperature + line + load. Ten millivolts includes all
    # additional local effects (noise, ripple, ground and distribution). Test it.
    var=.0125+.0025+.005
    rail=lambda nominal: [nominal*(1-var)-.010, nominal*(1+var)+.010]
    a,d=rail(5),rail(3.3)
    uv,ov=bracket(4.80,.009),bracket(5.20,.009)
    u9_high=uv[1]+.008*5.0
    ov_clear=ov[0]*(1-.008)
    u18=bracket(3.08,.02)
    u18_high=u18[1]*1.015
    au=sel['AVDD']['assert'][0]; du=sel['DVDD']['assert'][0]
    margins=dict(avdd_start_mv=(a[0]-max(u9_high,sel['AVDD']['release'][1]))*1e3,
                 avdd_unscreened_start_mv=(a[0]-max(u9_high,raw['AVDD']['release'][1]))*1e3,
                 avdd_ov_mv=(ov[0]-a[1])*1e3, ov_clear_mv=(ov_clear-a[1])*1e3,
                 dvdd_start_mv=(d[0]-max(u18_high,sel['DVDD']['release'][1]))*1e3,
                 input_min_uv_mv=(6.55-pack()['release'][1])*1e3,
                 avdd_fall_after_5us_mv=(au-4.75-.005*5)*1e3,
                 dvdd_fall_after_5us_mv=(du-2.97-.020*5)*1e3)
    for k,v in margins.items():
        if k not in ('avdd_unscreened_start_mv','ov_clear_mv'):
            check(v>0,k+' lost')
    check(a[0]>=4.75 and a[1]<5.25 and d[0]>=2.97 and d[1]<=3.60,'required rails')
    check(uv[0]>=4.75 and ov[1]<5.25, 'slow window outside ADC envelope')
    # These are imposed, testable envelopes. No maxima inferred from typical delays.
    caps = {s:rail_caps(s) for s in ['SLOT1','SLOT2','SOLO']}
    shutdown = [collapse(rate,c,td,tail) for rate,c,td,tail in
                product([.5,1,2,2.5,5,10,20,100],[22,44.1,56],[5,25,100],[0,5])]
    nominal=collapse(2,56,25,5)
    check(nominal['within_screen'] and not collapse(5,56,25,5)['within_screen'],'VREF sweep regression')
    vdrop_i=4.55/(val('R116')*.95)
    max_latency=50  # us to a fault marker. Independent capture within 10 us.
    timing=[]
    for rate,k in [(250,32777),(500,16393),(1000,8201)]:
        period_us=1e6/rate
        # 1 MHz, preselect 1 us, wait 2.5 us at end and 1.5 us deselected per slot.
        spi_us=2*(21*8+1+2.5+1.5)
        timing.append(dict(sps=rate,settle_us=k/2.048,period_us=period_us,
           raw_api_budget_us=period_us-spi_us-5, spi_pair_us=spi_us,
           quarantine_min_us=4*period_us+max_latency,chosen_hold_us=5*period_us))
    # Verify a pulse detector that may ignore short crossings does not produce a
    # fictitious hold. An unobserved event has no finite recorder error bound.
    test_grid=dict(rails=['base DVDD only','expansion DVDD only','both DVDD','AVDD per module','pack'],
      dvdd_floor_v=[3.20,3.15,3.12,3.10,3.08,3.04,3.00,2.97,2.90,2.70,2.50,1.8,0],
      avdd_floor_v=[4.93,4.89,4.85,4.81,4.78,4.75,4.70,4.5,2.7,.8,0],
      duration_us=[.05,.1,.25,.5,1,2,5,10,20,50,100,500,1000,10000,300000],
      slew_mv_us=[.1,.5,1,2,5,10,20,100,1000,'fastest measured source interruption'],
      phases=['clock rising','clock falling','START','each DRDY','CS1','between reads','CS2','radio peak','power up','restart'],
      fixtures=['solo','base+expansion'],temperatures_c=[10,25,40],
      result='test design only, no test results')
    # Distinguish certain static crossing from an unknown pulse response.
    grid=[]
    for rail,key,slow in [('DVDD','dvdd_floor_v',u18),('AVDD','avdd_floor_v',uv)]:
        def effect(v,p):
            return 'below both limits' if v<p[0] else ('no threshold crossing' if v>p[1] else 'corner dependent')
        for v in test_grid[key]:
            grid.append(dict(rail=rail,v=v,fast_trip=effect(v,sel[rail]['assert']),
                        slow_trip=effect(v,slow),response='characterize',capture_guaranteed=False))
    rc_max=val('R118')*1.015
    io_low=rc_max*15e-6
    rc_time=rc_max*25e-6*log((d[1]-io_low)/(.2*2.97-io_low)) # ohm*pF to us
    active_ua=1e6*(d[1]-.2)/(val('R118')*.985)+10
    check(io_low<.2*2.97 and active_ua<=100,'ADC controls')
    noise=lambda ohm:sqrt(4*1.380649e-23*298.15*ohm*39.5)*1e6
    # Illustrative DC hold-up currents. No implied minimum capacitance from nominal parts.
    return dict(candidate='A0.8 RC2',pcb_sha256=hashlib.sha256((A08/'kicad/neuronic_a08.kicad_pcb').read_bytes()).hexdigest(),
      status='Computed screens only. Credited dynamic protection requires fixture evidence.',
      screened_trip_v=sel,unscreened_sensitivity_v=raw,pack_thresholds_v=pack(),
      ldo_rail_v=dict(avdd=a,dvdd=d),u9_v=dict(uv=uv,ov=ov,max_uv_release=u9_high,min_ov_clear=ov_clear),
      u18_v=dict(fall=u18,max_release=u18_high),margins_mv=margins,nominal_uf=caps,
      power=dict(dissipation_40ma_avdd_w=(10.2-a[0])*.040,delta_t_avdd_c=(10.2-a[0])*.040*167.8,
          delta_t_dvdd_20ma_c=(10.2-d[0])*.020*167.8,
          hottest_bleed_mw=1e3*5.25**2/(val('R50')*.98),
          min_uf_for_40ma_2mv_us=40/2, ldoreverse_v_limit=.30,ldoreverse_screen_v=.25),
      shutdown=dict(vref_initial_v=4.55,peak_a=vdrop_i,peak_resistor_w=vdrop_i*4.55,
         stored_mj=.5*56e-3*4.55**2,max_tau_us=56*10.6, bounded_scenario=nominal,sweep=shutdown),
      digital=dict(disabled_15ua_v=io_low,pulldown_25pf_us=rc_time,active_ua_at_vcc_minus_200mv=active_ua,
          drdy2_at_2v97_min_v=.9*2.97*9850/(9850+1015),
          y1_oe_max_us=.1+3/(2.048*.99995),clock_period_ns=1000/2.048,pair=timing),
      detection=dict(u18_qualified_hold_ms=[130,270],u10_qualified_hold_ms=[12,28],
        local_off_target_us=5, edge_capture_target_us=10, marker_target_us=max_latency,
        escaped_pairs_if_envelope_tested_and_queue_correct=0,
        if_missed_or_unbounded='No finite upper bound. Archive raw only, invalidate epoch, investigate.'),
      johnson_uv_rms_0p5_40={str(r):noise(r) for r in (100,680,10000,200000,400000,410714)},
      fixture_matrix=test_grid,static_trip_grid=grid)

def clean(x):
    if isinstance(x,float):return round(x,8)
    if isinstance(x,list):return [clean(i) for i in x]
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    return x

if __name__=='__main__':
    data=clean(model())
    out.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('Limits screens complete. Pending physical evidence. Margins (mV)',data['margins_mv'])
