import json, random
from pathlib import Path
import streamlit as st

st.set_page_config(page_title='Rechtsgeschiedenis | Study Studio',page_icon='⚖️',layout='centered')
st.markdown('''<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
.stApp{background:linear-gradient(150deg,#f8f5f0,#eef3f2 65%,#f6f1ea);color:#18333a;font-family:'DM Sans',sans-serif}
h1,h2,h3{font-family:'Playfair Display',serif!important;color:#163b3b!important}
.block-container{max-width:860px;padding-top:2rem;padding-bottom:4rem}
div.stButton>button[kind=primary],div.stFormSubmitButton>button[kind=primary]{background:#146c69;border:0;border-radius:12px;color:white;font-weight:700;padding:.65rem 1.4rem}
div.stButton>button,div.stDownloadButton>button{border-radius:12px}
[data-testid="stMetric"]{background:white;border:1px solid #e4e9e6;border-radius:16px;padding:1rem}
.hero{padding:1.6rem 1.8rem;border-radius:22px;background:#123e43;color:#fff;margin-bottom:1.2rem;box-shadow:0 12px 35px #143d3d18}
.hero h1{color:#fff!important;margin:0;font-size:2.5rem}.hero p{color:#d5e6e2;margin:.5rem 0 0}
.eyebrow{color:#f4c98c;letter-spacing:.15em;font-size:.72rem;font-weight:700}
.tag{display:inline-block;background:#e4eee9;color:#165c58;border-radius:999px;padding:.25rem .7rem;font-size:.8rem;font-weight:700}
</style>''',unsafe_allow_html=True)

questions=json.loads(Path(__file__).with_name('questions.json').read_text(encoding='utf-8'))
sets=sorted({q['set'] for q in questions})
byid={q['id']:q for q in questions}
for key,default in [('progress',{}),('current',None),('feedback',None),('scope',None),('previous',None)]:
 if key not in st.session_state:st.session_state[key]=default

st.markdown('<div class="hero"><span class="eyebrow">STUDY STUDIO · RECHTSGESCHIEDENIS</span><h1>Leer het recht kennen.</h1><p>Van begrippen naar inzicht. In jouw tempo, zonder klok.</p></div>',unsafe_allow_html=True)

with st.sidebar:
 st.header('Mijn voortgang')
 completed=sum(1 for v in st.session_state.progress.values() if v['score']==2)
 st.metric('Vragen beheerst',f'{completed} / {len(questions)}')
 for s in sets:
  ids=[q['id'] for q in questions if q['set']==s and q['mode']=='Kwartetkennis']
  n=sum(st.session_state.progress.get(i,{}).get('score',-1)==2 for i in ids)
  st.caption(f'{s}: {n}/{len(ids)} kwartetvragen beheerst')
  st.progress(n/len(ids))
 st.divider()
 st.download_button('Voortgang opslaan',json.dumps(st.session_state.progress,ensure_ascii=False,indent=2),'mijn_voortgang.json','application/json')
 upload=st.file_uploader('Eerder opgeslagen voortgang laden',type='json')
 if upload and st.button('Herstel voortgang'):
  try:
   data=json.load(upload)
   if not isinstance(data,dict) or any(k not in byid or not isinstance(v,dict) or v.get('score') not in [0,1,2] for k,v in data.items()):raise ValueError()
   st.session_state.progress=data;st.session_state.current=None;st.session_state.feedback=None;st.rerun()
  except (ValueError,json.JSONDecodeError):st.error('Ongeldig voortgangsbestand.')
 st.caption('Deze proefversie slaat niet automatisch tussen bezoeken op. Download je voortgang na het oefenen.')

st.subheader('Stel je oefensessie samen')
selected=st.multiselect('1 · Welke kwartetten?',sets,default=sets,help='Selecteer één of meer kwartetten. Nieuwe kwartetten verschijnen automatisch wanneer hun vragen zijn toegevoegd.')
mode=st.radio('2 · Welke leerstof?', ['Kwartetkennis','Verdieping','Combinatie'],horizontal=True,help='Kwartetkennis gebruikt alleen informatie op de kaarten. Verdieping bevat aanvullende uitleg en verbanden.')
strategy=st.radio('3 · Hoe wil je oefenen?',['Slim oefenen','Alles oefenen','Herhalen'],horizontal=True)
st.caption('Slim oefenen geeft zwakke vragen meer kans. Alles oefenen behandelt elke beschikbare vraag eenmaal per ronde. Herhalen richt zich op eerdere fouten of gedeeltelijke antwoorden.')

scope=(tuple(sorted(selected)),mode,strategy)
if st.session_state.scope!=scope:
 st.session_state.scope=scope;st.session_state.current=None;st.session_state.feedback=None;st.session_state.queue=[]

pool=[q for q in questions if q['set'] in selected and (mode=='Combinatie' or q['mode']==mode)]
if strategy=='Herhalen':pool=[q for q in pool if st.session_state.progress.get(q['id'],{}).get('score',2)<2]

c1,c2,c3=st.columns(3)
c1.metric('Kwartetten',len(selected));c2.metric('Vragen beschikbaar',len(pool));c3.metric('Zonder tijdslimiet','✓')

def next_question():
 if not pool:return None
 if strategy=='Alles oefenen':
  if not st.session_state.get('queue'):
   st.session_state.queue=[q['id'] for q in pool];random.shuffle(st.session_state.queue)
  return st.session_state.queue.pop()
 weights=[]
 for q in pool:
  p=st.session_state.progress.get(q['id'])
  weights.append(5 if p is None else {0:8,1:5,2:1}[p['score']])
 candidates=[q for q in pool if q['id']!=st.session_state.previous] or pool
 return random.choices(candidates,weights=[weights[pool.index(q)] for q in candidates],k=1)[0]['id']

if not selected:st.warning('Selecteer minimaal één kwartet.')
elif not pool:st.info('Geen vragen in deze selectie. Kies een andere oefenvorm of selecteer een ander kwartet.')
elif st.session_state.current is None:
 if st.button('Start mijn sessie →',type='primary'):
  st.session_state.current=next_question();st.rerun()
else:
 q=byid[st.session_state.current]
 st.divider()
 st.markdown(f'<span class="tag">{q["set"]} · {q["mode"]} · {q["topic"]}</span>',unsafe_allow_html=True)
 st.markdown('### '+q['q'])
 if st.session_state.feedback is None:
  with st.form('answer'):
   if q['type']=='mc':response=st.radio('Jouw antwoord',q['options'],index=None)
   else:response=st.text_area('Jouw antwoord',height=130,placeholder='Schrijf het in je eigen woorden...')
   submit=st.form_submit_button('Bekijk feedback',type='primary')
  if submit:
   if response is None or not str(response).strip():st.warning('Vul eerst een antwoord in.')
   else:st.session_state.feedback=response;st.rerun()
 else:
  st.markdown('**Jouw antwoord**');st.write(st.session_state.feedback)
  if q['type']=='mc':
   good=st.session_state.feedback==q['options'][q['answer']]
   (st.success if good else st.warning)('Goed gezien!' if good else 'Nog niet helemaal.')
   st.write('**Correct antwoord:** '+q['options'][q['answer']]);st.write(q['why'])
   score=2 if good else 0
  else:
   st.info('Vergelijk zelf met het modelantwoord. De app beoordeelt open tekst nog niet automatisch.')
   st.write('**Modelantwoord:** '+q['model'])
   st.write('**Let op deze punten:**')
   for c in q['checks']:st.write('• '+c)
   score=st.radio('Hoe volledig was je antwoord?',[0,1,2],format_func=lambda x:['Nog niet','Gedeeltelijk','Goed'][x],index=None)
  certainty=st.radio('Hoe zeker was je?',['Ik gokte','Ik twijfelde','Ik wist het zeker'],index=None)
  if st.button('Volgende vraag →',type='primary'):
   if score is None or certainty is None:st.warning('Kies eerst je beoordeling en zekerheid.')
   else:
    adjusted=min(score,1) if certainty=='Ik gokte' else score
    old=st.session_state.progress.get(q['id'],{})
    st.session_state.progress[q['id']]={'score':adjusted,'certainty':certainty,'attempts':old.get('attempts',0)+1}
    st.session_state.previous=q['id'];st.session_state.feedback=None
    st.session_state.current=next_question();st.rerun()
 st.button('Terug naar start',on_click=lambda:st.session_state.update(current=None,feedback=None))

with st.expander('Over de bronnen en grenzen van deze versie'):
 st.write('Kwartetkennis: vragen zijn opgesteld op basis van de vier gefotografeerde kaarten Politieke filosofie. Verdieping: aanvullende uitleg en vergelijkingen, dus niet uitsluitend de kaarttekst. Er wordt tijdens het oefenen geen webinformatie opgehaald.')
 st.write('De kwartetkaart over de natiestaat vereenvoudigt Rousseaus positie over vertegenwoordiging. De verdieping bespreekt die nuance; de kwartetmodus toetst alleen wat de kaart zelf zegt.')
 st.write('Momenteel is één kwartet beschikbaar. De app ondersteunt de selectie van meerdere kwartetten zodra die aan questions.json worden toegevoegd. Geen account, geen centrale database en geen automatische AI-beoordeling.')
