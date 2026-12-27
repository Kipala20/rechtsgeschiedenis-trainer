import json, random
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title='Rechtsgeschiedenis Trainer',page_icon='⚖️',layout='centered')
st.markdown('<style>.stApp{background:#f6f7f4}.block-container{max-width:900px}h1,h2,h3{color:#164c4b!important}</style>',unsafe_allow_html=True)
data=json.loads(Path(__file__).with_name('content.json').read_text(encoding='utf-8'))
for key,val in {'progress':{},'excluded':[],'selected':None,'q':None,'answer':None,'essay_stage':'select','essay_plan':[],'essay_text':'','essay_review':{},'revision':0,'loaded':False,'available':None}.items():
 if key not in st.session_state:st.session_state[key]=val

# Optional nonblocking browser persistence. Existing browser_store/index.html is reused.
try:
 store=components.declare_component('rg_browser_store_fixed',path=str(Path(__file__).parent/'browser_store'))
 response=store(payload={'progress':st.session_state.progress,'excluded':st.session_state.excluded,'selected':st.session_state.selected},revision=st.session_state.revision,enabled=st.session_state.loaded,key='browser_store_fixed',default=None)
 if not st.session_state.loaded and isinstance(response,dict) and response.get('event')=='loaded':
  saved=response.get('payload')
  if isinstance(saved,dict) and isinstance(saved.get('progress'),dict) and isinstance(saved.get('excluded'),list):
   st.session_state.progress=saved['progress'];st.session_state.excluded=saved['excluded'];st.session_state.selected=saved.get('selected')
  st.session_state.available=response.get('available');st.session_state.loaded=True;st.rerun()
except Exception:
 pass

def persist():st.session_state.revision+=1
def reset_question():st.session_state.q=None;st.session_state.answer=None;st.session_state.essay_stage='select';st.session_state.essay_plan=[];st.session_state.essay_text='';st.session_state.essay_review={}
def mark(score):
 q=st.session_state.q
 old=st.session_state.progress.get(q['id'],{})
 st.session_state.progress[q['id']]={'score':score,'attempts':old.get('attempts',0)+1}
 persist();reset_question();st.rerun()

def exclude():
 st.session_state.excluded=list(set(st.session_state.excluded+[st.session_state.q['id']]))
 persist();reset_question();st.rerun()

st.title('Rechtsgeschiedenis · Study Studio')
st.caption('Essaytraining in twee stappen · zonder tijdsdruk · kwartetten en tentamenstof')
with st.sidebar:
 st.header('Voortgang')
 st.metric('Geoefende vragen',len(st.session_state.progress))
 st.metric('Goed beheerst',sum(v.get('score')==2 for v in st.session_state.progress.values()))
 st.download_button('Download reservekopie',json.dumps({'progress':st.session_state.progress,'excluded':st.session_state.excluded,'selected':st.session_state.selected},ensure_ascii=False,indent=2),'voortgang.json','application/json')
 uploaded=st.file_uploader('Reservekopie herstellen',type='json')
 if uploaded and st.button('Herstellen'):
  try:
   obj=json.load(uploaded)
   if not isinstance(obj['progress'],dict) or not isinstance(obj['excluded'],list):raise ValueError()
   st.session_state.progress=obj['progress'];st.session_state.excluded=obj['excluded'];st.session_state.selected=obj.get('selected');persist();st.rerun()
  except (ValueError,KeyError,TypeError):st.error('Ongeldig bestand')
 if st.session_state.excluded:
  with st.expander('Uitgesloten vragen'):
   for x in list(st.session_state.excluded):
    if st.button('Terugzetten: '+x,key='restore'+x):st.session_state.excluded.remove(x);persist();st.rerun()
 st.caption('Browseropslag werkt op dezelfde laptop en browser, als de browser dit toestaat. Bewaar regelmatig een reservekopie.')

sets=sorted({x['set'] for x in data['cards']})
selected=st.multiselect('Kies kwartetten',sets,default=sets if st.session_state.selected is None else [s for s in st.session_state.selected if s in sets])
if selected!=st.session_state.selected:st.session_state.selected=selected;persist()
mode=st.selectbox('Oefenvorm',['Essaytraining','Begrippen definiëren','Tentamengerichte meerkeuze','Tijdlijn','Denkers matchen','Denker → idee typen','Idee → denker typen'])
source=st.radio('Bron',['Kwartetten','Tentamenstof','Beide'],horizontal=True)
settings=(tuple(selected),mode,source)
if st.session_state.get('settings')!=settings:
 st.session_state.settings=settings;reset_question()

cards=[c for c in data['cards'] if c['set'] in selected and c['id'] not in st.session_state.excluded]

def choose_question():
 if mode=='Essaytraining':
  pool=[x for x in data['essays'] if 'essay:'+x['title'] not in st.session_state.excluded]
  if not pool:return None
  e=random.choice(pool);return {'kind':'essay','id':'essay:'+e['title'],**e}
 if mode=='Begrippen definiëren':
  pool=[{'id':c['id'],'term':c['term'],'definition':c['definition']} for c in cards] if source!='Tentamenstof' else []
  if source!='Kwartetten':pool += [{'id':'extra:'+x['term'],**x} for x in data['extra'] if 'extra:'+x['term'] not in st.session_state.excluded]
  if not pool:return None
  weights=[6 if x['id'] not in st.session_state.progress else {0:9,1:5,2:1}.get(st.session_state.progress[x['id']]['score'],4) for x in pool]
  c=random.choices(pool,weights=weights,k=1)[0];return {'kind':'open','id':c['id'],'prompt':'Definieer: '+c['term'],'model':c['definition']}
 if mode=='Tentamengerichte meerkeuze':
  pool=[x for x in data['exam'] if 'exam:'+x['id'] not in st.session_state.excluded]
  if source=='Kwartetten':pool=[x for x in pool if any(c['term']==x['link'] for c in cards)]
  if not pool:return None
  x=random.choice(pool);return {'kind':'mc','id':'exam:'+x['id'],'prompt':'Welke uitspraak over '+x['topic']+' is het meest juist?','options':random.sample([x['correct']]+x['wrong'],3),'model':x['correct']}
 if mode=='Tijdlijn':
  pool=[x for x in data['timeline'] if (any(c['term']==x['name'] for c in cards) or source!='Kwartetten') and 'timeline:'+x['name'] not in st.session_state.excluded]
  if len(pool)<2:return None
  chosen=random.sample(pool,min(4,len(pool)));return {'kind':'order','id':'order:'+'|'.join(sorted(x['name'] for x in chosen)),'items':chosen,'prompt':'Zet de gebeurtenissen van vroeg naar laat.'}
 pool=[x for x in data['thinkers'] if 'thinker:'+x['name'] not in st.session_state.excluded]
 if source=='Kwartetten':pool=[x for x in pool if any(x['name'].lower() in (c['term']+' '+c['definition']).lower() for c in cards)]
 if not pool:return None
 if mode=='Denkers matchen':
  if len(pool)<2:return None
  chosen=random.sample(pool,min(5,len(pool)));return {'kind':'match','id':'match:'+'|'.join(sorted(x['name'] for x in chosen)),'items':chosen,'prompt':'Koppel elke denker aan zijn idee.'}
 x=random.choice(pool)
 return {'kind':'open','id':'thinker:'+x['name']+mode,'prompt':('Welk idee hoort bij '+x['name']+'?' if mode.startswith('Denker') else 'Welke denker hoort bij dit idee: '+x['idea']+'?'),'model':x['idea'] if mode.startswith('Denker') else x['name']}

if st.button('Nieuwe oefening',type='primary'):
 reset_question();st.session_state.q=choose_question();st.rerun()
q=st.session_state.q
if q is None:st.info('Kies een oefenvorm en klik op Nieuwe oefening.')
else:
 st.divider()
 if st.button('Deze vraag is niet relevant',key='exclude'):exclude()
 if q['kind']=='essay':
  st.subheader(q['title'])
  st.write({'Onrechtmatige daad, industrialisatie en rechtssociologie':'Hoe is de juridische beoordeling van schade door de tijd veranderd? Verklaar de belangrijkste maatschappelijke en juridische ontwikkelingen.','Nederlandse Opstand en Glorious Revolution':'Waarom ontstonden uit twee vroegmoderne omwentelingen verschillende staatsvormen? Vergelijk de historische oorzaken en rechtsopvattingen.','Volksvertegenwoordiging van Republiek tot algemeen kiesrecht':'Hoe veranderde de vertegenwoordiging van burgers in Nederland door de eeuwen heen? Bouw een historisch betoog.','Gewoonterecht na 1550':'Hoe veranderde de plaats van ongeschreven recht in het rechtsstelsel vanaf de vroegmoderne tijd? Verklaar de oorzaken en gevolgen.'}.get(q['title'],q['prompt']))
  st.caption('Stap 1: maak eerst zelf een structuur. De antwoordpunten blijven verborgen tot na het essay.')
  # Selection cards include plausible distractors; no rubric is shown until after writing.
  options_by_title={
   'Onrechtmatige daad, industrialisatie en rechtssociologie':[
    ('Industriële Revolutie en maatschappelijke problemen',1,1),('Opkomst van rechtssociologie',2,1),('Legistische benadering van de rechter',3,1),('Lindenbaum/Cohen en maatschappelijke betamelijkheid',4,1),('Middenweg in de rechtswetenschap',5,1),('Nieuw Burgerlijk Wetboek',6,1),('Plakkaat van Verlatinge',0,0),('Congres van Wenen',0,0)],
   'Nederlandse Opstand en Glorious Revolution':[
    ('Habsburgse centralisatie en privileges',1,1),('Nederlandse Opstand en Plakkaat van Verlatinge',2,1),('Republiek met Staten en stadhouder',3,1),('Engelse common law en gemengd bestuur',4,1),('Glorious Revolution en Bill of Rights',5,1),('Napoleontische codificatie',0,0),('Cultuurstelsel',0,0)],
   'Volksvertegenwoordiging van Republiek tot algemeen kiesrecht':[
    ('Vertegenwoordiging in de Republiek',1,1),('Amerikaanse en Franse Revolutie',2,1),('Staatsbestel na 1815',3,1),('Grondwet 1848 en kiesrecht',4,1),('Politieke partijen en algemeen kiesrecht',5,1),('Romano-canonieke strafprocedure',0,0),('Restitutieleer',0,0)],
   'Gewoonterecht na 1550':[
    ('Gewoonterecht als rechtsbron rond 1550',1,1),('Centralisatie en homologatie',2,1),('Codificatie rond begin negentiende eeuw',3,1),('Kritiek van handelsjuristen en Historische School',4,1),('Rechtssociologie en open normen',5,1),('Verenigde Naties',0,0),('Proces van Neurenberg',0,0)]
  }
  options=options_by_title.get(q['title'],[(str(i+1)+'. Historische ontwikkeling '+str(i+1),i+1,1) for i in range(len(q['rubric']))])
  if st.session_state.essay_stage=='select':
   st.markdown('### Stap 1A · Selecteer relevante ontwikkelingen')
   st.write('Kies uit de onderstaande mogelijkheden wat volgens jou in het betoog thuishoort. Er staan ook afleiders tussen. De juiste keuzes worden pas na het schrijven besproken.')
   choices=st.multiselect('Welke ontwikkelingen kies je?', [x[0] for x in options],key='essay_select')
   if st.button('Mijn selectie vastleggen',type='primary'):
    if len(choices)<2:st.warning('Selecteer minimaal twee ontwikkelingen.')
    else:
     st.session_state.essay_plan=choices
     st.session_state.essay_stage='order';st.rerun()
  elif st.session_state.essay_stage=='order':
   st.markdown('### Stap 1B · Zet je selectie in een logische volgorde')
   st.write('Kies voor iedere positie één ontwikkeling. Je kunt je selectie nog aanpassen.')
   ordered=[]
   for i in range(len(st.session_state.essay_plan)):
    ordered.append(st.selectbox(f'Positie {i+1}', ['Kies...']+st.session_state.essay_plan,key=f'essay_order_{i}'))
   if st.button('Terug naar selectie'):st.session_state.essay_stage='select';st.rerun()
   if st.button('Volgorde vastleggen en essay schrijven',type='primary'):
    if 'Kies...' in ordered or len(set(ordered))!=len(ordered):st.warning('Gebruik iedere ontwikkeling precies één keer.')
    else:st.session_state.essay_plan=ordered;st.session_state.essay_stage='write';st.rerun()
  elif st.session_state.essay_stage=='write':
   st.markdown('### Stap 2 · Schrijf je betoog')
   with st.expander('Mijn eigen opzet'):
    for i,line in enumerate(st.session_state.essay_plan,1):st.write(f'{i}. {line}')
   text=st.text_area('Jouw essay',value=st.session_state.essay_text,height=350,key='essay_input')
   st.caption(f'{len(text.split())} woorden. Richtlijn uit de oefententamens: 500 tot 600 woorden. Geen tijdslimiet.')
   if st.button('Essay afronden en controlepunten bekijken',type='primary'):
    if len(text.split())<30:st.warning('Schrijf eerst een uitgebreider betoog voordat je het controleert.')
    else:st.session_state.essay_text=text;st.session_state.essay_stage='review';st.rerun()
  else:
   st.markdown('### Stap 3 · Controleer wat je hebt behandeld')
   st.write('Vergelijk je essay met het antwoordmodel. Beoordeel ook je selectie en volgorde.')
   relevant=[x[0] for x in options if x[2]]
   st.write('**Relevante ontwikkelingen:** '+', '.join(relevant))
   st.write('**Jouw gekozen volgorde:** '+ ' → '.join(st.session_state.essay_plan))
   with st.expander('Mijn geschreven essay teruglezen'):
    st.write(st.session_state.essay_text)
   checks=[]
   for i,item in enumerate(q['rubric']):
    checks.append(st.checkbox(item,key=f'rubric_{i}'))
   missing=[x for x,ok in zip(q['rubric'],checks) if not ok]
   st.write(f'**Behandeld: {sum(checks)} van {len(checks)} onderdelen.**')
   if missing:
    st.warning('Nog oefenen:')
    for x in missing:st.write('• '+x)
    if st.button('Oefen ontbrekende onderdelen opnieuw'):
     st.session_state.essay_plan=missing;st.session_state.essay_stage='write';st.session_state.essay_text='';st.rerun()
   else:st.success('Je hebt alle controlepunten aangevinkt. Controleer ook de samenhang en nauwkeurigheid van je betoog.')
   st.caption('Dit is een zelfcontrole, geen automatische inhoudsanalyse of officieel cijfer.')
   if st.button('Afronden en voortgang opslaan',type='primary'):
    score=2 if not missing else 1 if sum(checks)>=len(checks)/2 else 0
    mark(score)
 elif st.session_state.answer is None:
  st.subheader(q['prompt'])
  with st.form('answer_form'):
   if q['kind']=='mc':answer=st.radio('Kies een antwoord',q['options'],index=None)
   elif q['kind']=='open':answer=st.text_area('Jouw antwoord')
   else:
    items=q['items'];options=[x['name'] for x in items] if q['kind']=='order' else [x['idea'] for x in items]
    answer=[st.selectbox('Plaats '+str(i+1) if q['kind']=='order' else x['name'],['Kies...']+options,key=f'choice_{i}') for i,x in enumerate(items)]
   if st.form_submit_button('Controleer antwoord'):
    if not answer or (isinstance(answer,str) and not answer.strip()) or (isinstance(answer,list) and ('Kies...' in answer or len(set(answer))!=len(answer))):st.warning('Vul eerst een volledig antwoord in.')
    else:st.session_state.answer=answer;st.rerun()
 else:
  if q['kind']=='open':
   st.write('**Modelantwoord:** '+q['model'])
   score=st.radio('Hoe volledig was jouw antwoord?',[0,1,2],format_func=lambda x:['Nog niet','Gedeeltelijk','Goed'][x],index=None)
  elif q['kind']=='mc':
   score=2 if st.session_state.answer==q['model'] else 0
   st.write('**Correct antwoord:** '+q['model'])
  elif q['kind']=='order':
   correct=[x['name'] for x in sorted(q['items'],key=lambda x:x['order'])]
   score=2 if st.session_state.answer==correct else 0;st.write(' → '.join(correct))
  else:
   correct=[x['idea'] for x in q['items']]
   score=2 if st.session_state.answer==correct else 0
   for x in q['items']:st.write(x['name']+' → '+x['idea'])
  if st.button('Opslaan en verder',type='primary'):
   if score is None:st.warning('Beoordeel eerst je antwoord.')
   else:mark(score)
with st.expander('Wat moet ik nog leren?'):
 for label,fn in {'Basiskennis':lambda x:x.startswith('c') or x.startswith('extra:'),'Verbanden en toepassing':lambda x:x.startswith(('exam:','order:','match:','thinker:')),'Essayvaardigheid':lambda x:x.startswith('essay:')}.items():
  values=[v for k,v in st.session_state.progress.items() if fn(k)]
  st.write(f'{label}: {sum(v.get("score")==2 for v in values)} van {len(values)} geoefende onderdelen goed beheerst')
