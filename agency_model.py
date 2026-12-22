"""Agency Framework visualizer, version 2. The original app is independent."""
import io
import json
import math

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Wedge, Patch
import streamlit as st

DOMAINS = ['Reasoning', 'Reading', 'Writing', 'Math', 'Attention', 'Planning', 'Language', 'Coordination', 'Social', 'Coping & Regulation']
SECTORS = ['Academics', 'Reasoning', 'Coping & Regulation', 'Social', 'Coordination', 'Language', 'Planning', 'Attention']
COLORS = dict(zip(DOMAINS, ['#304C6D', '#D9A73E', '#C98F38', '#E8BF63', '#D16A5B', '#6EA7A4', '#C98591', '#A97358', '#7D9B73', '#806A8F']))
CHILD = {'Academics':'School skills', 'Reasoning':'Thinking', 'Coping & Regulation':'Managing\nfeelings', 'Social':'Friendships', 'Coordination':'Movement', 'Language':'Using\nlanguage', 'Planning':'Making\na plan', 'Attention':'Focus'}
INK = '#2E4055'
BG = '#FAFAF8'

def render(scores, goals, mode, notes, reveal=8, widescreen=False):
    growth = mode != 'Report'
    child = mode == 'Child Feedback'
    fig = plt.figure(figsize=(12.8, 7.2) if widescreen else (9, 9), facecolor=BG)
    ax = fig.add_axes([.02, .12, .61, .76] if widescreen else [.035, .08, .93, .83])
    ax.set_aspect('equal'); ax.set_xlim(-1.69,1.69); ax.set_ylim(-1.69,1.69); ax.axis('off')
    order = ['Reasoning','Academics','Attention','Planning','Language','Coordination','Social','Coping & Regulation']
    for i, name in enumerate(SECTORS):
        start = 90 - i * 45
        subs = ['Reading','Writing','Math'] if name == 'Academics' else [name]
        span = 45 / len(subs)
        shown = order.index(name) < reveal
        for j, sub in enumerate(subs):
            hi = start-j*span; lo=hi-span; color=COLORS[sub]
            ax.add_patch(Wedge((0,0),1,lo,hi,facecolor=color,alpha=.12,edgecolor='white',lw=1.2))
            value = scores[sub]/100 if shown else 0
            goal = goals.get(sub,scores[sub])/100
            if growth and shown and goal > value:
                ax.add_patch(Wedge((0,0),goal,lo,hi,width=goal-value,facecolor=color,alpha=.42,edgecolor=color,hatch='///',lw=.8))
            if value:
                ax.add_patch(Wedge((0,0),value,lo,hi,facecolor=color,edgecolor='white',lw=1.3))
            if len(subs)>1:
                angle=math.radians((hi+lo)/2)
                ax.text(1.075*math.cos(angle),1.075*math.sin(angle),sub,ha='center',va='center',fontsize=9,color=INK)
        angle=math.radians(start-22.5); radius=1.37 if name=='Academics' else 1.29
        label=CHILD[name] if child else name.replace(' & ', ' &\n')
        ax.text(radius*math.cos(angle),radius*math.sin(angle),label,ha='center',va='center',fontsize=10.5 if widescreen else 12,weight='semibold',color=INK)
    ax.add_patch(Circle((0,0),1.62,fill=False,edgecolor='#DDBB62',lw=1.5))
    title={'Report':'Agency Profile','Parent Feedback':'Agency Profile: Growth Goals','Child Feedback':'My Agency Wheel'}[mode]
    fig.text(.05,.95,title,fontsize=23,weight='bold',color=INK,va='top')
    if growth:
        fig.legend(handles=[Patch(facecolor=INK,label='Today'),Patch(facecolor='#9CB0BD',hatch='///',label='Growth goal')],loc='lower center',bbox_to_anchor=(.32 if widescreen else .5,.045),ncol=2,frameon=False,fontsize=11)
    if widescreen:
        fig.text(.66,.76,'My next steps' if child else 'Targeted supports',fontsize=19,weight='bold',color=INK)
        import textwrap
        y=.68
        for domain, note in [(d,n) for d,n in notes.items() if n.strip()][:4]:
            fig.text(.66,y,CHILD.get(domain,domain).replace('\n',' ') if child else domain,fontsize=13,weight='bold',color=INK)
            wrapped=textwrap.fill(note,width=38,max_lines=3,placeholder='…')
            fig.text(.66,y-.035,wrapped,fontsize=11,color=INK,va='top')
            y-=.15
        if not any(n.strip() for n in notes.values()):
            fig.text(.66,.66,'Add personalized goals and supports\nin the profile editor.',fontsize=13,color=INK)
    fig.text(.05,.015,'AGENCY FRAMEWORK™  ·  Oren Boxer, Ph.D.',fontsize=9,color='#65727C')
    buf=io.BytesIO(); fig.savefig(buf,format='png',dpi=200,facecolor=BG); plt.close(fig)
    return buf.getvalue()

st.set_page_config(page_title='Agency Framework™ · v2',layout='wide')
st.title('Agency Framework™')
st.caption('Profile editor and feedback visualizer · Oren Boxer, Ph.D.')
mode=st.radio('Presentation mode',['Report','Parent Feedback','Child Feedback'],horizontal=True)
with st.expander('Open saved profile'):
    uploaded=st.file_uploader('Profile JSON',type='json')
    if uploaded is not None and st.button('Load profile'):
        try:
            saved=json.loads(uploaded.getvalue())
            values={}
            for d in DOMAINS:
                score=saved['scores'][d]; goal=saved.get('goals',{}).get(d)
                note=saved.get('notes',{}).get(d,'')
                if type(score) is not int or not 0<=score<=100 or (goal is not None and (type(goal) is not int or not 0<=goal<=100)) or not isinstance(note,str):
                    raise ValueError('Invalid profile values')
                values.update({f'current-{d}':score,f'goal-{d}':goal,f'note-{d}':note})
            st.session_state.update(values)
            st.success('Profile loaded.')
        except (ValueError, KeyError, TypeError, AttributeError):
            st.error('Please select a valid Agency Framework profile JSON file.')
with st.expander('Profile editor',expanded=True):
    st.caption('Enter current functioning and optional individualized growth goals. Goals are clinical targets.')
    cols=st.columns([2,1,1,3])
    for col,label in zip(cols,['Domain','Current','Growth goal','Goal / support']): col.markdown(f'**{label}**')
    scores={}; goals={}; notes={}
    for d in DOMAINS:
        a,b,c,e=st.columns([2,1,1,3]); a.write(d)
        scores[d]=b.number_input(f'{d} current',0,100,50,key=f'current-{d}',label_visibility='collapsed')
        goal=c.number_input(f'{d} growth goal',0,100,value=None,key=f'goal-{d}',label_visibility='collapsed',placeholder='Optional')
        goals[d]=max(scores[d],goal) if goal is not None else scores[d]
        notes[d]=e.text_input(f'{d} goal or support',key=f'note-{d}',label_visibility='collapsed',placeholder='Optional')
    data={'scores':scores,'goals':goals,'notes':notes}
    st.download_button('Save profile data',json.dumps(data,indent=2),'agency-profile.json','application/json')

st.subheader('Preview')
reveal=st.slider('Reveal domains',0,8,8) if mode=='Parent Feedback' else 8
format_choice=st.radio('Preview format',['Report (square)','Feedback slide (16:9)'],horizontal=True,index=int(mode!='Report'))
image=render(scores,goals,mode,notes,reveal,format_choice.endswith('16:9)'))
st.image(image,width='stretch')
a,b=st.columns(2)
a.download_button('Download report PNG',render(scores,goals,mode,notes,reveal,False),'agency-profile.png','image/png')
b.download_button('Download slide PNG',render(scores,goals,mode,notes,reveal,True),'agency-feedback.png','image/png')
