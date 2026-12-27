import streamlit as st, json,random,html
import streamlit.components.v1 as components
from pathlib import Path
st.set_page_config(page_title='Rechtsgeschiedenis Trainer 4',page_icon='⚖️',layout='wide')
d=json.loads(Path(__file__).with_name('content.json').read_text(encoding='utf-8'))
st.markdown('''<style>.stApp{background:#f5f6f3}.block-container{max-width:1050px}h1,h2,h3{color:#164a4b!important}div[data-testid="stMetric"]{background:white;border:1px solid #dce8e3;border-radius:12px;padding:12px}</style>''',unsafe_allow_html=True)
if 'progress' not in st.session_state:st.session_state.progress={}
if 'excluded' not in st.session_state:st.session_state.excluded=[]
if 'question' not in st.session_state:st.session_state.question=None
if 'feedback' not in st.session_state:st.session_state.feedback=None
if 'last' not in st.session_state:st.session_state.last=None
# Non-blocking optional browser persistence. Never stop the trainer while waiting.
if 'browser_loaded' not in st.session_state: st.session_state.browser_loaded=False
if 'browser_revision' not in st.session_state: st.session_state.browser_revision=0
if 'browser_selected' not in st.session_state: st.session_state.browser_selected=None
if 'browser_available' not in st.session_state: st.session_state.browser_available=None
if 'browser_pending' not in st.session_state: st.session_state.browser_pending=False
browser_store=components.declare_component('rg_browser_store_fixed',path=str(Path(__file__).parent/'browser_store'))
def changed():
 st.session_state.browser_revision+=1
 st.session_state.browser_pending=True

payload={'progress':st.session_state.progress,'excluded':st.session_state.excluded,'selected':st.session_state.browser_selected}
try:
 response=browser_store(payload=payload,revision=st.session_state.browser_revision,
                        enabled=st.session_state.browser_loaded and st.session_state.browser_pending,
                        key='browser_store_fixed',default=None)
except Exception:
 response=None
if not st.session_state.browser_loaded and isinstance(response,dict) and response.get('event')=='loaded':
 st.session_state.browser_loaded=True
 st.session_state.browser_available=bool(response.get('available'))
 old=response.get('payload')
 if isinstance(old,dict) and isinstance(old.get('progress'),dict) and isinstance(old.get('excluded'),list):
  st.session_state.progress=old['progress']
  st.session_state.excluded=old['excluded']
  if isinstance(old.get('selected'),list):
   st.session_state.browser_selected=old['selected']
   st.session_state.pop('chosen_sets',None)
 st.rerun()

st.title('⚖️ Rechtsgeschiedenis · Study Studio')
st.caption('Versie 4.2 · 12 kwartetten · oefententamen 2025 · zonder tijdsdruk of jaartallen stampen')
st.info('De oefenvragen zijn nieuw geformuleerd op basis van de kwartetten en het tentamen met antwoordmodel. Het tentamen is één voorbeeld, geen volledige syllabus. Open antwoorden beoordeel je zelf.')
with st.sidebar:
 st.header('Voortgang')
 st.metric('Vragen geoefend',len(st.session_state.progress))
 st.metric('Goed beheerst',sum(x.get('score')==2 for x in st.session_state.progress.values()))
 st.metric('Uitgesloten',len(st.session_state.excluded))
 st.download_button('Download reservekopie',json.dumps({'progress':st.session_state.progress,'excluded':st.session_state.excluded},ensure_ascii=False,indent=2),'voortgang_v4.json','application/json')
 file=st.file_uploader('Herstel reservekopie',type='json')
 if file and st.button('Herstellen'):
  try:
   x=json.load(file)
   if not isinstance(x.get('progress'),dict) or not isinstance(x.get('excluded'),list):raise ValueError()
   st.session_state.progress=x['progress'];st.session_state.excluded=x['excluded'];changed();st.rerun()
  except (ValueError,KeyError):st.error('Ongeldig bestand')
 st.caption('Browseropslag is optioneel. Gebruik dezelfde browser en laptop; download regelmatig een reservekopie.')
 if st.session_state.browser_available is False:st.warning('Browseropslag is niet beschikbaar. Gebruik de reservekopie.')
 elif not st.session_state.browser_loaded:st.caption('Browseropslag wordt op de achtergrond gecontroleerd. Oefenen blijft mogelijk.')
 if st.session_state.excluded:
  with st.expander('Uitgesloten vragen terugzetten'):
   for x in list(st.session_state.excluded):
    if st.button('Terugzetten: '+x,key='restore'+x):st.session_state.excluded.remove(x);changed();st.rerun()
sets=sorted({c['set'] for c in d['cards']})
selected=st.multiselect('Welke kwartetten wil je oefenen?',sets,default=sets if st.session_state.browser_selected is None else [v for v in st.session_state.browser_selected if v in sets],key='chosen_sets')
if st.session_state.browser_selected!=selected:
 st.session_state.browser_selected=list(selected)
 if st.session_state.browser_loaded:changed()
mode=st.selectbox('Oefenvorm',['Slim oefenen','Begrippen definiëren','Tijdlijn','Denkers matchen','Denker → idee typen','Idee → denker typen','Tentamengerichte meerkeuze','Tentamenbegrippen','Essaytraining'])
source=st.radio('Bron voor kennisvragen',['Kwartetten','Tentamenstof','Beide'],horizontal=True,help='Tentamengerichte vragen en essaytraining gebruiken altijd de aanvullende tentamenbron.')
if st.session_state.get('settings')!=(tuple(selected),mode,source):
 st.session_state.settings=(tuple(selected),mode,source);st.session_state.question=None;st.session_state.feedback=None
cards=[c for c in d['cards'] if c['set'] in selected and c['id'] not in st.session_state.excluded]
terms=[{'id':c['id'],'term':c['term'],'definition':c['definition'],'set':c['set']} for c in cards] if source!='Tentamenstof' else []
if source!='Kwartetten':terms += [{'id':'extra:'+x['term'],'term':x['term'],'definition':x['definition'],'set':'Tentamenstof'} for x in d['extra'] if 'extra:'+x['term'] not in st.session_state.excluded]
exam=[x for x in d['exam'] if 'exam:'+x['id'] not in st.session_state.excluded and (source!='Kwartetten' or any(c['term']==x['link'] for c in cards))]
thinkers=[x for x in d['thinkers'] if 'thinker:'+x['name'] not in st.session_state.excluded and (source!='Kwartetten' or any(x['name'].lower() in (c['term']+' '+c['definition']).lower() for c in cards))]
chron=[x for x in d['timeline'] if (any(c['term']==x['name'] for c in cards) or (source!='Kwartetten' and x['name'] in ['Grondwet 1848','Politieke partijvorming','Algemeen kiesrecht','Codificatie begin 19e eeuw'])) and 'timeline:'+x['name'] not in st.session_state.excluded]

def choose(pool):
 if not pool:return None
 weights=[6 if x['id'] not in st.session_state.progress else {0:9,1:5,2:1}[st.session_state.progress[x['id']]['score']] for x in pool]
 return random.choices(pool,weights=weights,k=1)[0]
def make_question():
 if mode in ('Slim oefenen','Begrippen definiëren','Tentamenbegrippen'):
  pool=terms if mode!='Tentamenbegrippen' else [x for x in terms if x['set']=='Tentamenstof']
  c=choose(pool);return {'kind':'open','id':c['id'],'prompt':'Definieer: '+c['term'],'answer':c['definition']} if c else None
 if mode=='Tentamengerichte meerkeuze':
  c=choose([{**x,'id':'exam:'+x['id']} for x in exam]);return {'kind':'mc','id':c['id'],'prompt':'Welke uitspraak over '+c['topic']+' is het meest juist?','options':random.sample([c['correct']]+c['wrong'],3),'answer':c['correct'],'source':'Oefententamen 2025, thematisch herformuleerd'} if c else None
 if mode=='Tijdlijn':
  if len(chron)<2:return None
  a=random.sample(chron,min(4,len(chron)));return {'kind':'order','id':'order:'+ '|'.join(sorted(x['name'] for x in a)),'items':a,'prompt':'Zet deze ontwikkelingen van vroeg naar laat.'}
 if mode=='Essaytraining':
  available=[x for x in d['essays'] if 'essay:'+x['title'] not in st.session_state.excluded];x=random.choice(available) if available else None;return {'kind':'essay','id':'essay:'+x['title'],'prompt':x['prompt'],'rubric':x['rubric'],'title':x['title']} if x else None
 if not thinkers:return None
 if mode=='Denkers matchen':
  if len(thinkers)<2:return None
  a=random.sample(thinkers,min(5,len(thinkers)));return {'kind':'match','id':'match:'+ '|'.join(sorted(x['name'] for x in a)),'items':a,'prompt':'Koppel elke denker aan zijn idee.'}
 t=random.choice(thinkers)
 if mode=='Denker → idee typen':return {'kind':'open','id':'thinker-idea:'+t['name'],'prompt':'Welk idee hoort bij '+t['name']+'?','answer':t['idea']}
 return {'kind':'open','id':'thinker-name:'+t['name'],'prompt':'Welke denker hoort bij dit idee? '+t['idea'],'answer':t['name']}

def record(score):
 q=st.session_state.question
 old=st.session_state.progress.get(q['id'],{})
 st.session_state.progress[q['id']]={'score':score,'attempts':old.get('attempts',0)+1}
 changed();st.session_state.question=make_question();st.session_state.feedback=None;st.rerun()
col1,col2=st.columns([1,1])
with col1:
 if st.button('Start / volgende oefening',type='primary'):
  st.session_state.question=make_question();st.session_state.feedback=None;st.rerun()
with col2:
 if st.button('Bekijk voortgang per kwartet'):
  for s in selected:
   cc=[c for c in cards if c['set']==s]
   n=sum(st.session_state.progress.get(c['id'],{}).get('score')==2 for c in cc)
   st.write(f'{s}: {n}/{len(cc)} begrippen beheerst')
   st.progress(n/max(1,len(cc)))
q=st.session_state.question
if q:
 st.divider();st.subheader(q.get('title','Oefenvraag'));st.markdown('### '+q['prompt'])
 if st.button('Niet relevant: uitsluiten',key='exclude'):
  st.session_state.excluded.append(q['id']);changed();st.session_state.question=None;st.session_state.feedback=None;st.rerun()
 if st.session_state.feedback is None:
  with st.form('answer'):
   if q['kind']=='mc':reply=st.radio('Kies één antwoord',q['options'],index=None)
   elif q['kind'] in ('open','essay'):reply=st.text_area('Jouw antwoord',height=220 if q['kind']=='essay' else 120)
   else:
    items=q['items'];options=[x['name'] for x in items] if q['kind']=='order' else [x['idea'] for x in items]
    reply=[st.selectbox(('Plaats '+str(i+1)) if q['kind']=='order' else x['name'],['Kies...']+options,key='pick'+str(i)) for i,x in enumerate(items)]
   sent=st.form_submit_button('Controleer antwoord')
  if sent:
   if reply is None or not reply or (isinstance(reply,str) and not reply.strip()) or (isinstance(reply,list) and ('Kies...' in reply or len(set(reply))<len(reply))):st.warning('Vul eerst een volledig antwoord in.')
   else:st.session_state.feedback=reply;st.rerun()
 else:
  reply=st.session_state.feedback
  if q['kind']=='mc':
   correct=reply==q['answer'];(st.success if correct else st.warning)('Goed!' if correct else 'Nog niet goed.');st.write('**Correct:** '+q['answer']);st.caption(q['source']);score=2 if correct else 0
  elif q['kind']=='order':
   ordered=[x['name'] for x in sorted(q['items'],key=lambda x:x['order'])];correct=reply==ordered
   (st.success if correct else st.warning)('Goed!' if correct else 'Nog niet goed.');st.write(' → '.join(ordered));score=2 if correct else 0
  elif q['kind']=='match':
   correct=reply==[x['idea'] for x in q['items']]
   (st.success if correct else st.warning)('Goed!' if correct else 'Nog niet goed.')
   for x in q['items']:st.write(x['name']+' → '+x['idea'])
   score=2 if correct else 0
  else:
   st.info('Zelfbeoordeling: de app leest en beoordeelt je tekst niet automatisch.')
   if q['kind']=='essay':
    st.write('**Controlepunten uit het antwoordmodel:**')
    for x in q['rubric']:st.write('• '+x)
    st.caption('Gebruik de punten als inhoudelijke checklist, niet als automatisch tentamencijfer.')
   else:st.write('**Modelantwoord:** '+q['answer'])
   score=st.radio('Hoe volledig was je antwoord?',[0,1,2],format_func=lambda x:['Nog niet','Gedeeltelijk','Goed'][x],index=None)
  if st.button('Opslaan en volgende',type='primary'):
   if score is None:st.warning('Kies eerst je beoordeling.')
   else:record(score)
st.divider()
with st.expander('Wat moet ik nog leren?'):
 st.caption('Beheersing per oefenvorm op basis van beantwoorde vragen. Niet geoefend betekent niet automatisch onvoldoende kennis.')
 categories={'Basiskennis':lambda k:k.startswith('c') or k.startswith('extra:'),'Toepassen en verbinden':lambda k:k.startswith('exam:') or k.startswith('order:') or k.startswith('match:') or k.startswith('thinker-'),'Essayvaardigheid':lambda k:k.startswith('essay:')}
 for label,fn in categories.items():
  records=[v for k,v in st.session_state.progress.items() if fn(k)]
  strong=sum(v.get('score')==2 for v in records)
  st.write(f'**{label}**: {strong} van {len(records)} geoefende vragen goed beheerst')
  if records:st.progress(strong/len(records))
  else:st.caption('Nog niet geoefend')
st.divider()
with st.expander('Over deze versie en het antwoordmodel'):
 st.write('25 nieuwe thematische meerkeuzevragen sluiten aan bij de 25 onderwerpen van het tentamen van 15 december 2025. Dit zijn geen kopieën van de originele opgaven. De twee essayalternatieven zijn verwerkt met inhoudelijke controlepunten uit het antwoordmodel.')
 st.write('De 12 kwartetten bevatten 48 beknopt samengevatte kaartbegrippen. Aanvullende tentamenbegrippen staan apart. De inhoud moet nog worden gecontroleerd tegen de officiële cursusliteratuur.')
 st.write('Vragen kunnen worden uitgesloten. De uitsluiting geldt voor dezelfde vraag-ID, niet automatisch voor alle andere vragen waarin hetzelfde begrip voorkomt. Voortgang wordt niet permanent bewaard zonder reservekopie.')
