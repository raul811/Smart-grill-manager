// Card test: renders the card in a minimal fake browser. Run: node tests/card.test.js
const assert=require('assert');
const out=[];const check=(...a)=>out.push(a.join(' '));
class El{constructor(t){this.tag=t;this.kids=[];this.style={};this.className='';this.textContent='';this.L={};this.hidden=false}append(...a){this.kids.push(...a)}replaceChildren(...a){this.kids=a}addEventListener(e,f){this.L[e]=f}set innerHTML(v){this._h=v}get innerHTML(){return this._h}dispatchEvent(e){toasts.push(e.detail&&e.detail.message)}}
const toasts=[],calls=[],asked=[];let graphCalls=0;
global.HTMLElement=El;global.CustomEvent=class{constructor(t,o){this.type=t;this.detail=o&&o.detail}};global.window={confirm:q=>{asked.push(q);return true}};global.localStorage={getItem:()=>null,setItem(){}};
const R={};global.customElements={get:n=>R[n],define:(n,c)=>R[n]=c};global.document={createElement:t=>R[t]?new R[t]():new El(t)};
require(require('path').join(__dirname,'..','custom_components','smart_grill_manager','frontend','smart-grill-card.js'));
const started=new Date(Date.now()-95*60000).toISOString();
const vals={cooking_stage:'smoking',chamber_sensor:'110',meat_1:'61',meat_2:'70',chamber_target:'120',meat_target:'93',probe_target_1:'93',probe_target_2:'74',smoke_duration:'60',planned_cook_minutes:'300',recipe:'Beef brisket',serve_at:new Date(Date.now()+4*3600e3).toISOString(),suggested_start:'unknown',profile_name:'',save_profile:'unknown',delete_profile:'unknown',lid_open:'on',notifications:'on',snooze_notifications:'unknown',test_notification:'unknown',control:'on',heater:'on',fan:'on',smoke_relay:'off',start_cook:'unknown',stop_cook:'unknown',reset_cook:'unknown',charcoal_added:'unknown'};
const states=Object.fromEntries(Object.entries(vals).map(([k,v])=>['x.'+k,{state:v,last_updated:'1',attributes:{unit_of_measurement:/chamber|meat_|probe_target/.test(k)?'°C':undefined,started_at:k==='cooking_stage'?started:undefined,snoozed:k==='notifications'?true:undefined,snoozed_until:k==='notifications'?new Date(Date.now()+20*60000).toISOString():undefined,destinations:k==='notifications'?2:undefined,snooze_minutes:k==='notifications'?20:undefined,options:k==='recipe'?['Custom','Beef brisket']:undefined,friendly_name:'Smoker '+k,smoke_control_sensor:k==='control'?'smoke':undefined}}]));
const rows=[];for(let i=0;i<30;i++)rows.push([i*2,100+i,null,40+i,40+i*0.8]);
const c=new R['smart-grill-card']();c.setConfig({device_id:'d'});
c.hass={language:'es',config:{unit_system:{temperature:'°C'}},devices:{d:{name:'Smoker'}},states,callService:async(...a)=>{calls.push(a)},
 callWS:async m=>(m.type==='smart_grill_manager/cook_samples'&&graphCalls++,m.type==='config/entity_registry/list')?Object.keys(vals).map(k=>({platform:'smart_grill_manager',device_id:'d',config_entry_id:'E',unique_id:'E_'+k,entity_id:'x.'+k})):{cooks:[{id:'current',label:'x'},{id:'h0',label:'y'}],selected:'current',series:['Chamber','Smoke','Meat 1','Meat 2'],samples:rows}};
const wait=()=>new Promise(r=>setTimeout(r,30));
(async()=>{await wait();await wait();
 const root=c.kids[0].kids[0];
 check('sections',root.kids.slice(2).map(w=>w.kids[0].textContent).join(' | '));
 const [grill,gauges,chips]=root.kids[2].kids[1].kids;
 check('probe 2 target gauge:',gauges.innerHTML.split('<svg').length-1,'gauges; chips',chips.kids.map(k=>k.textContent).join(', '));
 const profile=root.kids[4].kids[1].kids;check('profile rows',profile.length,profile.map(r=>r.kids[0]&&r.kids[0].textContent).join(' | '));
 const graph=root.kids[5].kids[1];check('graph select',graph.kids[0].tag,'svg path',graph.kids.at(-1).innerHTML.includes('<path'));
 // notification controls
 const nsec=root.kids[7]; const bar0=nsec.kids[1].kids.at(-1); check('notif section',nsec.kids[0].textContent,'|',nsec.kids[1].kids.slice(0,-1).map(r=>r.kids[0].textContent+'='+r.kids[1].textContent).join('; ')); check('controls',bar0.kids.map(b=>b.textContent).join(' | ')); check('main controls',root.kids[6].kids[1].kids[0].kids.map(b=>b.textContent).join(' | '));
 check('chips2',chips.kids.map(k=>k.textContent).join(', '));
 bar0.kids.find(b=>b.textContent==='Pausar').L.click();await wait();check('snooze Q:',asked.at(-1).split('\n')[0]);check('snooze call',calls.at(-1)[0]+'.'+calls.at(-1)[1],JSON.stringify(calls.at(-1)[2]));
 calls.length=0;bar0.kids.find(b=>b.textContent==='Desactivar notificaciones').L.click();await wait();check('bell call',calls.at(-1)[0]+'.'+calls.at(-1)[1],JSON.stringify(calls.at(-1)[2]));calls.length=0;
 // save profile
 const saveRow=profile.find(r=>r.kids&&r.kids[0]&&r.kids[0].textContent==='Nombre del perfil'); saveRow.kids[1].value='Mi costilla';
 const bar=profile.at(-1);bar.kids[0].L.click();await wait();check('save calls',calls.map(a=>a[0]+'.'+a[1]).join(','));check('Q:',asked.at(-1));
 calls.length=0; const sr=profile.find(r=>r.kids[0]&&r.kids[0].textContent==='Servir a las');sr.kids[1].kids[1].L.click();await wait();check('clear serve:',calls[0].slice(0,2).join('.'),JSON.stringify(calls[0][2]));
  // minimal card: no sections, no graph request, three buttons
  graphCalls=0; const mini=new R['smart-grill-mini-card'](); mini.setConfig({device_id:'d'}); mini.hass=c._hass; await wait(); await wait();
  const mroot=mini.kids[0].kids[0];
  check('mini',mroot.kids.length,'children; gauges',(mroot.kids[2].innerHTML.match(/<svg/g)||[]).length,'; buttons',mroot.kids.at(-1).kids.map(b=>b.textContent).join('|'),'; graph calls',graphCalls);
  const asMini=new R['smart-grill-card'](); asMini.setConfig({device_id:'d',layout:'minimal'}); asMini.hass=c._hass; await wait(); await wait();
  check('layout option',asMini.kids[0].kids[0].kids.length);
  // cold smoker with only a smoke sensor and a smoke relay
  const cv={cooking_stage:'smoking',smoke_sensor:'22',smoke_max:'30',smoke_setpoint:'25',smoke_duration:'120',recipe:'Cheese',control:'on',smoke_relay:'on',fan:'off',notifications:'on',start_cook:'unknown',stop_cook:'unknown',reset_cook:'unknown',snooze_notifications:'unknown',test_notification:'unknown'};
  const cs=Object.fromEntries(Object.entries(cv).map(([k,v])=>['x.'+k,{state:v,last_updated:'1',attributes:{unit_of_measurement:/smoke_(sensor|max|setpoint)/.test(k)?'°C':undefined,smoke_control_sensor:k==='control'?'smoke':undefined,started_at:k==='cooking_stage'?started:undefined,friendly_name:'Cold '+k}}]));
  const cold=new R['smart-grill-card'](); cold.setConfig({device_id:'d'});
  cold.hass={language:'es',config:{unit_system:{temperature:'°C'}},devices:{d:{name:'Cold'}},states:cs,callService:async(...a)=>{calls.push(a)},
    callWS:async m=>m.type==='config/entity_registry/list'?Object.keys(cv).map(k=>({platform:'smart_grill_manager',device_id:'d',config_entry_id:'E',unique_id:'E_'+k,entity_id:'x.'+k})):{cooks:[],selected:null,series:[],samples:[]}};
  await wait(); await wait();
  const croot=cold.kids[0].kids[0]; const cgrill=croot.kids[2].kids[1].kids[0].innerHTML; const cgauges=croot.kids[2].kids[1].kids[1].innerHTML;
  check('cold door',(cgrill.match(/>Humo</g)||[]).length,'smoke labels;',(cgrill.match(/>Cámara</g)||[]).length,'chamber labels; extra gauges',(cgauges.match(/<svg/g)||[]).length);
  check('cold chips',croot.kids[2].kids[1].kids[2].kids.map(k=>k.textContent).join(', '));
  check('cold profile',croot.kids[4].kids[1].kids.map(r=>r.kids[0]&&r.kids[0].textContent).join(' | '));
  const cbar=croot.kids[6].kids[1].kids[0]; asked.length=0; cbar.kids.find(b=>b.textContent==='Iniciar').L.click(); await wait();
  check('cold start Q',asked.at(-1).split('\n').join(' / '));
  // hidden sections do not appear and the graph is not requested
  graphCalls=0; const hid=new R['smart-grill-card'](); hid.setConfig({device_id:'d',hidden_sections:['graph','notifications','sensors']}); hid.hass=c._hass; await wait(); await wait();
  check('hidden',hid.kids[0].kids[0].kids.slice(2).map(w=>w.kids[0].textContent).join(' | '),'; graph calls',graphCalls);
  assert(out.some(l=>l.startsWith('sections')&&l.includes('Gráfica')),'sections translated');
  assert(out.some(l=>l.includes('graph select select svg path true')),'graph drawn');
  assert(out.some(l=>l.includes('Sonda de carne 2 objetivo')),'per-probe targets');
  assert(out.some(l=>l.includes('save calls text.set_value,button.press')),'save profile');
  assert(out.some(l=>l.includes('set_serve_time')),'clear serve time');
  assert(out.some(l=>l.startsWith('controls')&&l.includes('Pausar')&&l.includes('Reanudar')&&l.includes('Enviar prueba')&&l.includes('Desactivar notificaciones')),'notification buttons');
  assert(out.some(l=>l.startsWith('main controls')&&!l.includes('Pausar')&&l.includes('Iniciar')),'controls section has no notification buttons');
  assert(out.some(l=>l.startsWith('notif section ▾ Notificaciones')&&l.includes('Destinos=2')&&l.includes('En pausa hasta')),'notifications section rows');
  assert(out.some(l=>l.startsWith('mini 5 children; gauges 3')&&l.includes('Iniciar|Parar|Reiniciar')&&l.includes('graph calls 0')),'minimal card');
  assert(out.some(l=>l.startsWith('layout option 5')),'layout option');
  assert(out.some(l=>l.startsWith('hidden ')&&l.includes('Indicadores')&&l.includes('Perfil y temperaturas')&&l.includes('Controles')&&!l.includes('Gráfica')&&!l.includes('Notificaciones')&&!l.includes('Sensores')&&l.endsWith('graph calls 0')),'hidden sections');
  assert(out.some(l=>l.startsWith('cold door 1 smoke labels; 0 chamber labels; extra gauges 0')),'smoke gauge on the door, not duplicated');
  assert(out.some(l=>l.startsWith('cold chips')&&l.includes('Relé de humo: sensor de humo')),'cold smoke control chip');
  assert(out.some(l=>l.startsWith('cold profile')&&l.includes('Temperatura objetivo del humo')&&l.includes('Temperatura máxima del humo')&&!l.includes('cámara')),'cold profile rows');
  assert(out.some(l=>l.startsWith('cold start Q')&&l.includes('Smoke now 22')&&l.includes('Smoke thermostat target: 25')&&!l.includes('Chamber now')),'cold start question');
  assert(out.some(l=>l.startsWith('chips2')&&l.includes('En pausa')),'snoozed chip');
  assert(out.some(l=>l.startsWith('chips2')&&l.includes('Relé de humo: sensor de humo')),'smoke control chip');
  assert(out.some(l=>l.includes('snooze call button.press')),'snooze press');
  assert(out.some(l=>l.includes('bell call switch.toggle')),'bell toggle');
  console.log(out.join('\n'));console.log('CARD TESTS PASSED');
})();
