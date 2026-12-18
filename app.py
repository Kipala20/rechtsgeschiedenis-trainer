from pathlib import Path
import json
import streamlit as st
import streamlit.components.v1 as components
st.set_page_config(page_title='Rechtsgeschiedenis Trainer',page_icon='⚖️',layout='wide',initial_sidebar_state='collapsed')
st.markdown('<style>.block-container{padding:0;max-width:100%}header[data-testid="stHeader"]{display:none}iframe{border:0}</style>',unsafe_allow_html=True)
base=Path(__file__).parent
html=(base/'trainer.html').read_text(encoding='utf-8').replace('__DATA__',json.dumps(json.loads((base/'content.json').read_text(encoding='utf-8')),ensure_ascii=False).replace('</','<\\/'))
components.html(html,height=1600,scrolling=True)
