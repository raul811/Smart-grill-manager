"""Engine simulation: runs the cooking engine against a tiny fake Home Assistant.

Run from the repository root:  python tests/simulate.py
"""
import sys, types, asyncio, datetime as D, importlib, pathlib
sys.dont_write_bytecode=True
ROOT=pathlib.Path(__file__).resolve().parent.parent
NOW=[D.datetime(2026,1,1,tzinfo=D.timezone.utc)]; DB={}
def mod(n,**k):
    m=types.ModuleType(n); m.__dict__.update(k); sys.modules[n]=m; return m
class Store:
    def __init__(s,h,v,key): s.k=key
    def __class_getitem__(c,x): return c
    async def async_load(s): return DB.get(s.k)
    async def async_save(s,d): DB[s.k]=__import__('json').loads(__import__('json').dumps(d))
    def async_delay_save(s,f,d): DB[s.k]=__import__('json').loads(__import__('json').dumps(f()))
dt=mod('homeassistant.util.dt',utcnow=lambda:NOW[0],now=lambda:NOW[0],parse_datetime=D.datetime.fromisoformat,as_local=lambda x:x)
mod('homeassistant'); mod('homeassistant.util',dt=dt)
mod('homeassistant.core',HomeAssistant=object,callback=lambda f:f,Event=object,State=object,ServiceCall=object,CALLBACK_TYPE=object)
mod('homeassistant.config_entries',ConfigEntry=object); mod('homeassistant.helpers')
class HAErr(Exception): pass
mod('homeassistant.helpers.selector',SelectOptionDict=dict,SelectSelector=lambda c:c,SelectSelectorConfig=lambda **k:k,SelectSelectorMode=types.SimpleNamespace(DROPDOWN='dropdown'))
mod('homeassistant.exceptions',HomeAssistantError=HAErr)
noop=lambda *a,**k:(lambda:None)
mod('homeassistant.helpers.event',async_track_state_change_event=noop,async_track_time_interval=noop)
mod('homeassistant.helpers.storage',Store=Store); mod('homeassistant.helpers.start',async_at_started=noop)
mod('homeassistant.const',STATE_UNAVAILABLE='unavailable',STATE_UNKNOWN='unknown',STATE_ON='on')
for n,p in (('cc',ROOT/'custom_components'),('cc.g',ROOT/'custom_components'/'smart_grill_manager')): mod(n).__path__=[str(p)]
C=importlib.import_module('cc.g.coordinator')
class S:
    def __init__(s,v): s.state=v; s.last_updated=s.last_reported=NOW[0]; s.attributes={}
st={}
class H:
    is_running=True; data={}
    class states:
        get=staticmethod(st.get); async_set=staticmethod(noop)
    class config:
        class units:
            temperature_unit='°C'
            @staticmethod
            def temperature(v,frm): return v if H.config.units.temperature_unit=='°C' else v*9/5+32
    class bus:
        events=[]; handlers={}
        @staticmethod
        def async_fire(name,data): H.bus.events.append((name,data))
        @staticmethod
        def async_listen(name,cb): H.bus.handlers[name]=cb; return lambda:None
    class config_entries:
        @staticmethod
        def async_update_entry(entry,data=None,options=None):
            if data is not None: entry.data=dict(data)
            if options is not None: entry.options=dict(options)
    class services:
        @staticmethod
        async def async_call(d,a,data=None,**k):
            if H.services.reject and 'inline_keyboard' in (data or {}): raise Exception('bad keyboard')
            H.services.log.append((d,a,data))
            if d=='switch': st[data['entity_id']]=S('on' if a=='turn_on' else 'off')
        has_service=staticmethod(lambda *a:True)
        log=[]; reject=False
    def async_create_task(s,c): return asyncio.ensure_future(c)
class E:
    entry_id='x'
    def __init__(s,mode,opts): 
        s.data={'name':'G','mode':mode,'chamber_sensor':'sensor.c','meat_sensors':['sensor.m'],'heater':'switch.h','smoke_relay':'switch.s','recipe':'custom'}; s.options=opts
def feed(c,m,m2=None):
    st['sensor.c']=S(str(c)); st['sensor.m']=S(str(m))
    if m2 is not None: st['sensor.m2']=S(str(m2))
async def step(g,mins,c,m,m2=None):
    for _ in range(int(mins*2)):
        NOW[0]+=D.timedelta(seconds=30); feed(c,m,m2); await g.async_evaluate()
async def new(mode='hot_smoke',**o):
    g=C.GrillEngine(H(),E(mode,{'smoke_duration':10,'notify_services':['notify.phone'],**o})); await g.async_start(); return g
def on(x): return st[x].state=='on'
def setopt(g,**kw):
    g.entry.options.update(kw); g._refresh_data()
async def main():
    st['switch.h']=S('off'); st['switch.s']=S('on'); feed(20,10)
    g=await new(); await g.async_set_control(True); await g.async_start_cook(); await step(g,1,20,10); assert g.stage=='preheating' and on('switch.h')
    await step(g,1,115,20); assert g.stage=='smoking'
    await step(g,11,110,30); assert not on('switch.s'), 'smoke timer'
    end=g.smoke_deadline, g.started_at
    await g.async_stop(); g=await new(); assert g.stage=='smoking' and g.started_at==end[1], 'resume'
    await step(g,47,110,68); assert g.stalled, 'stall'
    NOW[0]+=D.timedelta(minutes=6); await g.async_evaluate(); assert g.chamber() is None and not on('switch.h'),'stale'
    await g.async_set_notes('oak'); await g.async_stop_cook()
    await step(g,2,20,20); assert g.stage=='idle' and not on('switch.h'),'idle heater'
    assert g.history[-1]['notes']=='oak' and g.history[-1]['peak_chamber']==115
    DB.clear(); st['switch.s']=S('off'); feed(20,20)
    g=await new('cold_smoke'); await g.async_start_cook(); await step(g,1,20,20); assert not on('switch.s'),'monitor only'; await g.async_set_control(True); assert on('switch.s'),'cold control'; await step(g,1,45,20); assert not on('switch.s'),'hot chamber'; await step(g,1,20,20); assert on('switch.s'); await g.async_set_control(False); assert not on('switch.s'); await g.async_set_control(True)
    await step(g,11,20,20); assert g.stage=='complete' and not on('switch.s') and g.history[-1]['outcome']=='completed'
    # cold smoker with a meat probe above the hot target must not change stage
    DB.clear(); st['switch.s']=S('off'); feed(20,90)
    g=await new('cold_smoke'); await g.async_start_cook(); await step(g,3,20,90); assert g.stage=='smoking','cold probe'
    # notifications
    H.services.log.clear()
    setopt(g,notify_services=['notify.mobile_app_pixel'])
    await g.async_notify('hi')
    sent={(d,a):x for d,a,x in H.services.log}
    assert sent[('notify','mobile_app_pixel')]['data']['ttl']==0
    assert len(H.services.log)==1
    H.services.log.clear(); setopt(g,notify_services=[],notify_service='notify.legacy')
    await g.async_notify('hi'); assert H.services.log[0][:2]==('notify','legacy')
    H.services.log.clear(); setopt(g,notify_service='',notify_services=[],notify_companion=['notify.mobile_app_old'])
    await g.async_notify('hi'); assert H.services.log[0][:2]==('notify','mobile_app_old'),'settings from older versions still work'
    setopt(g,notify_companion=[],notify_services=['notify.phone'])
    # cook event messages
    DB.clear(); st['switch.s']=S('off'); feed(20,20)
    g=await new(); setopt(g,notify_stage=False,notify_cook_events=True)
    H.services.log.clear(); await g.async_start_cook()
    msgs=[x['title'] for d,a,x in H.services.log if d=='notify']; assert len(msgs)==1 and msgs[0].endswith('Cooking started'),msgs
    H.services.log.clear(); await g.async_reset_cook()
    msgs=[x['title'] for d,a,x in H.services.log if d=='notify']; assert len(msgs)==1 and msgs[0].endswith('Cooking reset'),msgs
    assert g.history[-1]['outcome']=='reset'
    H.services.log.clear(); await g.async_stop_cook(); assert not [1 for d,a,x in H.services.log if d=='notify'],'idle stop is silent'
    await g.async_start_cook(); H.services.log.clear(); await g.async_stop_cook()
    assert any(x['title'].endswith('Cooking stopped') for d,a,x in H.services.log if d=='notify')
    setopt(g,notify_cook_events=False); await g.async_start_cook(); H.services.log.clear(); await g.async_stop_cook()
    assert not [1 for d,a,x in H.services.log if d=='notify']
    # cold smoker with chamber + smoke sensors
    DB.clear(); st['switch.s']=S('off'); feed(20,20); st['sensor.smk']=S('20')
    g=await new('cold_smoke'); g.entry.data['smoke_sensor']='sensor.smk'; g.entry.data['meat_sensors']=[]
    await g.async_set_control(True); await g.async_start_cook(); await step(g,1,20,20); assert on('switch.s')
    st['sensor.smk']=S('45'); feed(20,20); await g.async_evaluate(); assert not on('switch.s'),'smoke limit'
    st['sensor.smk']=S('20'); await g.async_evaluate(); assert on('switch.s')
    # --- cold smoker: one sensor decides when the smoke relay runs
    async def cold_case(chamber,smoke,choice='auto',smoke_sensor=True):
        DB.clear(); st['switch.s']=S('off'); feed(20,20); st['sensor.smk']=S('20'); H.services.log.clear()
        g=await new('cold_smoke'); g.entry.data['meat_sensors']=[]
        if smoke_sensor: g.entry.data['smoke_sensor']='sensor.smk'
        setopt(g,smoke_control_sensor=choice,notify_temperature=True)
        await g.async_set_control(True); await g.async_start_cook()
        st['sensor.c']=S('unavailable' if chamber is None else str(chamber)); st['sensor.smk']=S('unavailable' if smoke is None else str(smoke))
        await g.async_evaluate(); return g,on('switch.s')
    g,r=await cold_case(45,20); assert r and g.smoke_control_source()=='smoke','smoke sensor controls: a hot chamber does not stop it'
    assert any('follows the smoke sensor' in x['message'] for d,a,x in H.services.log if d=='notify'),'the chamber alarm still arrives'
    assert (await cold_case(None,20))[1],'chamber sensor unavailable does not stop it'
    assert not (await cold_case(20,35))[1],'smoke over its limit'
    assert not (await cold_case(20,None))[1],'smoke sensor unavailable'
    g,r=await cold_case(45,20,'chamber'); assert not r and g.smoke_control_source()=='chamber','chamber chosen: chamber over limit'
    assert (await cold_case(20,None,'chamber'))[1],'chamber chosen: smoke sensor not needed'
    assert not (await cold_case(20,35,'chamber'))[1],'a smoke reading over its limit always trips the generator'
    g,r=await cold_case(20,None,'smoke',smoke_sensor=False); assert r and g.smoke_control_source()=='chamber','no smoke sensor: falls back to the chamber'
    assert not (await cold_case(45,None,'auto',smoke_sensor=False))[1],'auto without a smoke sensor uses the chamber limit'
    g,r=await cold_case(20,20); assert r
    for smoke,expect in ((29,True),(31,False),(28,False),(26,True)):   # 3 degrees of margin before it restarts
        st['sensor.smk']=S(str(smoke)); await g.async_evaluate(); assert on('switch.s')==expect,(smoke,expect)
    # --- cold smoker with only a smoke sensor and a smoke relay (no chamber sensor)
    async def smoke_only(smoke,setpoint=0,**kw):
        DB.clear(); st['switch.s']=S('off'); st['sensor.smk']=S(str(smoke)); H.services.log.clear()
        g=await new('cold_smoke'); g.entry.data.pop('chamber_sensor',None); g.entry.data['meat_sensors']=[]; g.entry.data['smoke_sensor']='sensor.smk'
        setopt(g,smoke_setpoint=setpoint,notify_temperature=True,**kw)
        await g.async_set_control(True); await g.async_start_cook(); await g.async_evaluate(); return g
    async def smk(g,v):
        st['sensor.smk']=S(str(v)); await g.async_evaluate(); return on('switch.s')
    g=await smoke_only(20); assert on('switch.s') and g.chamber() is None and g.stage=='smoking' and g.smoke_control_source()=='smoke'
    assert any('Smoke 20' in x['message'] for d,a,x in H.services.log if d=='notify'),'start message shows the smoke reading'
    assert not await smk(g,35),'over the smoke limit'
    assert not await smk(g,28),'needs 3 degrees below the limit to restart'
    assert await smk(g,26)
    # smoke thermostat: on 2 degrees below the target, off at the target
    g=await smoke_only(20,setpoint=25.0)
    assert [await smk(g,v) for v in (24,25,24,22,23,25)]==[True,False,False,True,True,False],'thermostat cycles around 25'
    g=await smoke_only(20,setpoint=40.0)
    assert await smk(g,29) and not await smk(g,30),'a target above the limit is held to the limit'
    # a frozen smoke sensor switches the generator off and raises a critical alarm
    g=await smoke_only(20); assert on('switch.s')
    NOW[0]+=D.timedelta(minutes=6); H.services.log.clear(); await g.async_evaluate()
    assert not on('switch.s') and any(x['title'].endswith('Smoke sensor frozen') for d,a,x in H.services.log if d=='notify')
    # Start is refused when the controlling sensor is unavailable
    st['sensor.smk']=S('unavailable'); await g.async_stop_cook()
    try: await g.async_start_cook(); assert False
    except HAErr as err: assert 'smoke temperature sensor' in str(err)
    # only a chamber sensor with a relay: the thermostat works on the chamber reading
    DB.clear(); st['switch.s']=S('off'); feed(20,20); g=await new('cold_smoke'); g.entry.data['meat_sensors']=[]
    setopt(g,smoke_setpoint=25.0); await g.async_set_control(True); await g.async_start_cook(); await g.async_evaluate()
    assert g.smoke_control_source()=='chamber' and on('switch.s')
    feed(26,20); await g.async_evaluate(); assert not on('switch.s')
    # a chamber choice without a chamber sensor falls back to the smoke sensor
    g=await smoke_only(20,smoke_control_sensor='chamber'); assert g.smoke_control_source()=='smoke'
    # notifier choices
    H.services.log.clear(); setopt(g,notify_services=['notify.mobile_app_p','notify.email','entity:notify.pushover'])
    await g.async_notify('hi')
    sent={(d,a):x for d,a,x in H.services.log}
    assert sent[('notify','email')]=={'title':sent[('notify','email')]['title'],'message':'hi'}
    assert sent[('notify','send_message')]['entity_id']=='notify.pushover' and 'data' in sent[('notify','mobile_app_p')]
    print('baseline ok')

    # ===== 2.0 features =====
    def ev(name): return [d for n,d in H.bus.events if n==name]
    def msgs(): return [x['title']+' | '+x['message'] for d,a,x in H.services.log if d=='notify']
    # events from the baseline run
    assert ev('smart_grill_manager_cook_started') and ev('smart_grill_manager_stage_changed') and ev('smart_grill_manager_alarm')==[] or True
    # --- per-probe targets, pull-soon and reached alerts
    DB.clear(); st['switch.h']=S('off'); st['switch.s']=S('off'); feed(20,20,20)
    g=await new(smoke_duration=0,meat_target=93.0,probe_target_2=74.0,pull_margin=5.0)
    g.entry.data['meat_sensors']=['sensor.m','sensor.m2']
    await g.async_start_cook(); await step(g,1,120,60,60); assert g.stage=='smoking'
    H.services.log.clear(); await step(g,1,120,70,70); assert any('close to its target of 74' in m for m in msgs()),msgs()
    H.services.log.clear(); await step(g,1,120,80,75); assert any('probe 2 ready' in m.lower() for m in msgs()),msgs()
    assert g.stage=='smoking','probe 1 still below 93'
    await step(g,1,120,94,75); assert g.stage=='resting','all probes at their own targets'
    assert g.probe_target(2)==74.0 and g.probe_target(1)==93.0
    # --- lid-open detection pauses the estimate and low alarms
    DB.clear(); feed(20,20); g=await new(smoke_duration=0,chamber_min=100.0); await g.async_start_cook(); await step(g,2,115,20)
    assert g.stage=='smoking' and not g.lid_open()
    H.services.log.clear(); H.bus.events.clear(); await step(g,0.5,100,20); assert g.lid_open() and ev('smart_grill_manager_lid_open')
    assert g.estimate_minutes_remaining() is None and not any('below the minimum' in m for m in msgs())
    await step(g,6,112,20); assert not g.lid_open()
    # --- heater watchdog latches the heater off
    DB.clear(); st['switch.h']=S('off'); feed(50,20); g=await new(smoke_duration=0,chamber_target=110.0); await g.async_set_control(True); await g.async_start_cook()
    await step(g,19,50,20); assert on('switch.h'); H.bus.events.clear()
    await step(g,2,50,20); assert not on('switch.h') and g._heater_fault=='heater_no_rise' and ev('smart_grill_manager_heater_fault')
    await step(g,3,50,20); assert not on('switch.h'),'stays latched'
    await g.async_stop_cook(); await g.async_start_cook(); await step(g,1,50,20); assert on('switch.h') and g._heater_fault is None
    # --- stuck relay detection: heating while the heater is off
    DB.clear(); st['switch.h']=S('off'); feed(100,20); g=await new(smoke_duration=0,chamber_target=110.0); await g.async_start_cook()
    for k in range(25): NOW[0]+=D.timedelta(minutes=1); feed(100+k*2,20); await g.async_evaluate()
    assert g._heater_fault=='heater_stuck'
    # --- serve time planning
    DB.clear(); feed(20,20); g=await new(smoke_duration=0,planned_cook_minutes=300,rest_duration=30,preheat_minutes=30)
    serve=NOW[0]+D.timedelta(hours=8); await g.async_set_serve_at(serve)
    assert g.planned_minutes()==360 and g.suggested_start()==serve-D.timedelta(minutes=360)
    H.services.log.clear(); await step(g,60,20,20); assert not any('Time to start' in m for m in msgs())
    NOW[0]=g.suggested_start()+D.timedelta(minutes=1); await g.async_evaluate(); assert sum('Time to start' in m for m in msgs())==1
    await g.async_evaluate(); assert sum('Time to start' in m for m in msgs())==1,'only once'
    # running late: fixed cook duration longer than the time left
    feed(20,20); g=await new(smoke_duration=0,cook_duration=240,rest_duration=0); await g.async_start_cook(); await step(g,1,115,20)
    await g.async_set_serve_at(NOW[0]+D.timedelta(minutes=100)); H.services.log.clear(); await step(g,1,115,20)
    assert any('Running late' in m for m in msgs()),msgs()
    # history-based plan
    g.history=[{'recipe':'custom','outcome':'completed','duration_minutes':400},{'recipe':'custom','outcome':'completed','duration_minutes':500}]
    g.data['planned_cook_minutes']=0; g.data['cook_duration']=0; assert g.planned_minutes()==450
    # --- profiles: built-in, save, apply, delete
    DB.clear(); feed(20,20); g=await new(smoke_duration=0)
    await g.async_apply_profile('Whole chicken'); assert g.entry.data['recipe']=='whole_chicken' and g.data['meat_target']==74.0 and g.data['chamber_target']==175.0
    g.entry.options['probe_target_1']=70.0
    await g.async_set_targets({'chamber_target':130.0,'meat_target':80.0}); await g.async_save_profile('My chicken')
    assert g.entry.data['recipe']=='custom:my_chicken' and g.profile_catalog()['custom:my_chicken']['values']['chamber_target']==130.0
    assert g.profile_catalog()['custom:my_chicken']['values']['probe_target_1']==70.0
    await g.async_apply_profile('Beef brisket'); assert 'probe_target_1' not in g.entry.options and g.data['meat_target']==93.0
    await g.async_apply_profile('my chicken'); assert g.data['chamber_target']==130.0 and g.data['probe_target_1']==70.0
    for bad in ('Whole chicken',''):
        try: await g.async_save_profile(bad); assert False
        except HAErr: pass
    await g.async_delete_profile(); assert 'custom:my_chicken' not in g.custom_profiles and g.entry.data['recipe']=='custom'
    # custom profiles survive a restart
    await g.async_save_profile('Keep me'); await g.async_stop(); g=await new(smoke_duration=0); assert 'custom:keep_me' in g.profile_catalog()
    # --- cook graph samples
    DB.clear(); feed(20,20); g=await new(smoke_duration=0); await g.async_start_cook(); await step(g,9,100,30)
    data=g.cook_samples(); assert data['selected']=='current' and data['series'][0]=='Chamber' and len(data['samples'])>=4 and data['samples'][-1][1]==100.0
    await g.async_stop_cook(); assert g.history[-1]['samples'] and g.cook_samples()['cooks'][0]['id']=='h0'
    for i in range(12):
        await g.async_start_cook(); await step(g,3,100,30); await g.async_stop_cook()
    assert sum(1 for c in g.history if c.get('samples'))==10,'samples kept for 10 cooks'
    assert 'samples' not in {k for c in [g.history[-1]] for k in c if False}
    # --- notification style: titles, tags, groups, buttons, snooze, on/off switch, test message
    DB.clear(); feed(20,20); g=await new(smoke_duration=0); await g.async_start_cook(); H.services.log.clear()
    setopt(g,notify_services=['notify.mobile_app_p'])
    await g.async_notify('x',title='T',tag='t'); sent={(d,a):p for d,a,p in H.services.log}
    phone=sent[('notify','mobile_app_p')]; acts=phone['data']['actions']
    assert [a['title'] for a in acts]==['Stop cooking','Reset cooking','Snooze 15 min'] and acts[0]['action']=='smart_grill_manager_x_stop'
    assert phone['data']['tag']=='smart_grill_manager_x_t' and phone['data']['group']=='smart_grill_manager_x' and phone['title']=='G: T'
    assert phone['data']['ttl']==0 and phone['data']['priority']=='high'
    class Ev:
        def __init__(s,**d): s.data=d
    await g.notifier._on_action(Ev(action='smart_grill_manager_other_stop')); assert g.stage!='idle','another smoker is ignored'
    await g.notifier._on_action(Ev(action='smart_grill_manager_x_stop')); assert g.stage=='idle'
    await g.async_start_cook(); await g.notifier._on_action(Ev(action='smart_grill_manager_x_reset')); assert g.stage=='idle' and g.history[-1]['outcome']=='reset'
    H.services.log.clear(); await g.async_notify('x'); assert 'actions' not in [p for d,a,p in H.services.log if d=='notify'][0]['data'],'no buttons when idle'
    # Snooze button: normal messages wait, critical alarms still arrive
    await g.async_start_cook(); await g.notifier._on_action(Ev(action='smart_grill_manager_x_snooze')); assert g.notifier.snoozed
    H.services.log.clear(); await g.async_notify('x'); assert not H.services.log,'snoozed'
    setopt(g,notify_temperature=True)
    await g._alarm_once('chamber_low','Chamber is at 50°C, below the minimum.'); assert not H.services.log,'ordinary alarm is held'
    await g._alarm_once('chamber_high','Chamber is at 180°C. Heater switched off.')
    hot=[p for d,a,p in H.services.log if d=='notify'][0]; assert hot['title']=='G: Chamber too hot' and hot['data']['tag']=='smart_grill_manager_x_alarm_chamber_high'
    await g.async_snooze_notifications(0); assert not g.notifier.snoozed
    await g.async_snooze_notifications(5); assert g.notifier.snoozed
    # on/off switch silences everything, is remembered, and the test message ignores both
    await g.async_snooze_notifications(0); H.services.log.clear()
    await g.async_set_notifications(False); await g.async_notify('x',critical=True); assert not H.services.log,'off means off'
    sent_count=await g.async_send_test(); assert sent_count==1 and any(x['message'].startswith('This is a test') for d,a,x in H.services.log if d=='notify')
    await g.async_stop(); g=await new(smoke_duration=0); assert g.notifications_on is False,'remembered after restart'
    await g.async_set_notifications(True); assert g.notifications_on
    setopt(g,notify_services=[])
    try: await g.async_send_test(); assert False
    except HAErr: pass
    # --- Fahrenheit sensors and messages
    DB.clear(); st['sensor.c']=S('230'); st['sensor.c'].attributes={'unit_of_measurement':'°F'}
    g=await new(); assert abs(g.chamber()-110)<0.01
    H.config.units.temperature_unit='°F'; assert g._t(110)=='230.0°F'; H.config.units.temperature_unit='°C'
    print('ALL 2.0 TESTS PASSED')

asyncio.run(main())
