"""Reusable Streamlit UI helpers."""
import html
import streamlit as st

def inject():
    st.markdown("""<style>
    .stApp{background:#f2f4f7;color:#16212c}
    section[data-testid="stSidebar"]{background:#fff}
    .bm-card{background:#fff;border:1px solid #dde2e8;border-radius:12px;padding:1rem 1.2rem;margin:.6rem 0}
    .bm-stat{background:#fff;border:1px solid #dde2e8;border-radius:12px;padding:1rem}
    .bm-stat b{font-size:1.8rem;display:block}
    .bm-muted{color:#5b6775}
    </style>""",unsafe_allow_html=True)

def page_header(title, subtitle, stage):
    steps=["Set up","Analyze","Review"]
    trail=" · ".join(("● " if i==stage else "○ ")+s for i,s in enumerate(steps))
    st.title(title)
    st.caption(subtitle)
    st.caption(trail)
    st.divider()

def card(title, body, tag=None, accent=False):
    tag_html=f'<small>{html.escape(tag)}</small>' if tag else ""
    border="border-left:4px solid #2d4bdb;" if accent else ""
    st.markdown(f'<div class="bm-card" style="{border}">{tag_html}<h3>{html.escape(title)}</h3>{body}</div>',unsafe_allow_html=True)

def stat(col,label,value,note=""):
    col.markdown(f'<div class="bm-stat"><b>{html.escape(str(value))}</b>{html.escape(label)}<br><small>{html.escape(note)}</small></div>',unsafe_allow_html=True)

def sentiment_bar(label,pos,neu,neg,right=""):
    total=max(pos+neu+neg,1)
    st.write(f"**{label}** — {right}")
    st.progress(pos/total)
    st.caption(f"Positive {pos} · Neutral {neu} · Negative {neg}")

def value_bar(label,share,right=""):
    st.write(f"**{label}** — {right}")
    st.progress(max(0,min(1,share/100)))
