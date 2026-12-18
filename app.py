import json, random
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="Rechtsgeschiedenis Trainer", page_icon="📚", layout="centered")
QUESTIONS=json.loads(Path(__file__).with_name('questions.json').read_text(encoding='utf-8'))
BY_ID={q['id']:q for q in QUESTIONS}
TOPICS=['Montesquieu','Sociaal contract','Volkssoevereiniteit','Natiestaat','Verbanden']
if 'progress' not in st.session_state: st.session_state.progress={}
if 'current' not in st.session_state: st.session_state.current=None
if 'feedback' not in st.session_state: st.session_state.feedback=None
if 'attempt' not in st.session_state: st.session_state.attempt=0

st.title('Rechtsgeschiedenis Trainer')
st.caption('Politieke filosofie | eerstejaars rechten | oefenen zonder tijdsdruk')
st.info('Proefversie met 20 vragen uit één kwartet. Open antwoorden beoordeel je zelf met een modelantwoord en controlepunten. Geen AI-beoordeling.')

with st.sidebar:
 st.header('Jouw oefenstand')
 for topic in TOPICS:
  qs=[q for q in QUESTIONS if q['topic']==topic]
  done=[st.session_state.progress[q['id']] for q in qs if q['id'] in st.session_state.progress]
  mastered=sum(1 for x in done if x['score']>=2)
  st.write(f'**{topic}**: {mastered}/{len(qs)} voldoende beheerst')
 st.divider()
 st.download_button('Bewaar mijn voortgang',json.dumps(st.session_state.progress,ensure_ascii=False,indent=2),'mijn_voortgang.json','application/json')
 uploaded=st.file_uploader('Laad eerder bewaarde voortgang',type=['json'])
 if uploaded and st.button('Voortgang herstellen'):
  try:
   data=json.load(uploaded)
   if not isinstance(data,dict) or any(k not in BY_ID or not isinstance(v,dict) or v.get('score') not in (0,1,2) for k,v in data.items()): raise ValueError()
   st.session_state.progress=data; st.session_state.current=None; st.session_state.feedback=None; st.rerun()
  except (ValueError,json.JSONDecodeError): st.error('Dit is geen geldig voortgangsbestand.')
 st.caption('Bewaar je voortgang via de knop. Bij verversen of opnieuw openen kan de sessie verdwijnen. Upload het bestand om verder te gaan.')

choice=st.selectbox('Wat wil je oefenen?',['Slim oefenen (aanbevolen)']+TOPICS)

def pick():
 pool=[q for q in QUESTIONS if choice.startswith('Slim') or q['topic']==choice]
 # Nog niet geoefend eerst, daarna zwakke antwoorden; af en toe bekende stof.
 weights=[]
 for q in pool:
  p=st.session_state.progress.get(q['id'])
  weights.append(5 if p is None else (7 if p['score']==0 else 4 if p['score']==1 else 1))
 return random.choices(pool,weights=weights,k=1)[0]['id']

if st.session_state.current is None:
 if st.button('Start met oefenen',type='primary'):
  st.session_state.current=pick();st.session_state.feedback=None;st.rerun()
else:
 q=BY_ID[st.session_state.current]
 st.subheader(q['topic'])
 st.caption(f"Niveau {q['level']} van 3 · {'Meerkeuze' if q['type']=='mc' else 'Open vraag'}")
 st.markdown('### '+q['q'])
 if st.session_state.feedback is None:
  with st.form('answer_form'):
   if q['type']=='mc':
    response=st.radio('Kies een antwoord',q['options'],index=None)
   else:
    response=st.text_area('Jouw antwoord',height=140,placeholder='Formuleer je antwoord in eigen woorden...')
   sent=st.form_submit_button('Controleer antwoord',type='primary')
  if sent:
   if not response or not str(response).strip(): st.warning('Vul eerst een antwoord in.')
   else:
    st.session_state.feedback=response;st.rerun()
 else:
  st.markdown('**Jouw antwoord:**')
  st.write(st.session_state.feedback)
  if q['type']=='mc':
   correct=q['options'][q['answer']]
   good=st.session_state.feedback==correct
   (st.success if good else st.error)('Goed!' if good else 'Nog niet goed.')
   st.write('**Juiste antwoord:** '+correct)
   st.write(q['explanation'])
   score=2 if good else 0
  else:
   st.success('Vergelijk je antwoord met het modelantwoord. Dit is geen automatische beoordeling.')
   st.write('**Modelantwoord:** '+q['model'])
   st.write('**Controlepunten:**')
   for c in q['criteria']: st.write('• '+c)
   score=st.radio('Hoe volledig was je antwoord?',options=[0,1,2],format_func=lambda x:{0:'Nog niet: belangrijke onderdelen ontbreken',1:'Gedeeltelijk: de kern is er, maar niet alles',2:'Goed: alle belangrijke punten benoemd'}[x],index=None)
  certainty=st.radio('Hoe zeker was je?', ['Ik gokte','Ik twijfelde','Ik wist het zeker'],index=None)
  if st.button('Volgende vraag',type='primary'):
   if score is None or certainty is None: st.warning('Kies eerst je beoordeling en zekerheid.')
   else:
    # Een correct antwoord met gok-zekerheid telt voorlopig als gedeeltelijk beheerst.
    adjusted=min(score,1) if certainty=='Ik gokte' else score
    st.session_state.progress[q['id']]={'score':adjusted,'certainty':certainty,'attempts':st.session_state.progress.get(q['id'],{}).get('attempts',0)+1}
    st.session_state.current=pick();st.session_state.feedback=None;st.session_state.attempt+=1;st.rerun()

st.divider()
with st.expander('Over de inhoud en de proefversie'):
 st.write('Bron: de vier aangeleverde kwartetkaarten Politieke filosofie (Montesquieu, Sociaal contract, Volkssoevereiniteit en Natiestaat). De vragen zijn didactisch uitgewerkt en niet geverifieerd tegen het universitaire studieboek.')
 st.write('Let op: de kaart over de natiestaat vereenvoudigt Rousseaus positie over vertegenwoordiging. De app benoemt die nuance expliciet. Gebruik voor tentamenvoorbereiding ook de verplichte literatuur.')
 st.write('Adaptief betekent hier: onbeantwoorde en fout beantwoorde vragen krijgen een hogere kans. Er is nog geen tijdgestuurde herhaling, account of centrale opslag.')
