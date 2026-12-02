import csv, io, html, re
import streamlit as st
import ui
from backend import PLATFORMS, STEPS, run_analysis

st.set_page_config(page_title="Brand Monitoring",page_icon="📡",layout="wide")
ui.inject()
ss=st.session_state
ss.setdefault("stage",0)
ss.setdefault("report",None)

with st.sidebar:
    st.header("Monitoring settings")
    brand=st.text_input("Brand or company","Hugging Face")
    n=st.number_input("Total results",5,50,15,step=5)
    platforms=st.multiselect("Sources",list(PLATFORMS),default=["linkedin","x","web"],format_func=PLATFORMS.get)
    days=st.selectbox("Time window",[7,30,90],index=1,format_func=lambda d:f"Last {d} days")
    competitors_text=st.text_input("Competitors (comma-separated)")
    start=st.button("Start analysis",type="primary",use_container_width=True)
    reset=st.button("Reset",use_container_width=True)

if reset:
    ss.stage=0; ss.report=None; st.rerun()
if start:
    if not brand.strip() or not platforms:
        st.sidebar.error("Enter a brand and choose at least one source.")
    else:
        ss.settings={"brand":brand.strip(),"n":int(n),"platforms":platforms,"days":days,"competitors":[x.strip() for x in competitors_text.split(",") if x.strip()][:4]}
        ss.stage=1; st.rerun()

if ss.stage==0:
    ui.page_header("Brand monitoring","Explore brand mentions, sentiment, risk and competitor benchmarks.",0)
    a,b=st.columns(2)
    with a: ui.card("Monitor multiple sources","<p>Choose LinkedIn, X, web, news and Reddit sample sources, with a 7/30/90-day window.</p>","Collection",True)
    with b: ui.card("Sentiment and risk","<p>Review sentiment, topics, risk flags, summary, suggested actions and downloadable reports.</p>","Analysis",True)
    ui.card("Data mode","<p>Sample mode is enabled by default. Live collection is not configured until you connect your own provider in backend.py.</p>")
elif ss.stage==1:
    s=ss.settings
    ui.page_header(f'Analyzing {s["brand"]}',"Preparing the report.",1)
    progress=st.progress(0)
    status=st.empty()
    def update(i):
        progress.progress((i+1)/len(STEPS))
        status.write(STEPS[i])
    ss.report=run_analysis(s,update)
    ss.stage=2; st.rerun()
else:
    r=ss.report
    ui.page_header(f"{r.brand}: brand report",f"{len(r.mentions)} mentions · {len(r.by_platform)} sources · last {r.days} days",2)
    if r.demo:
        st.warning("Synthetic sample data is displayed; no live social platforms were queried."+ (f" Provider error: {r.error}" if r.error else ""))
    positive=sum(m.label=="pos" for m in r.mentions)
    high=sum(m.risk=="high" for m in r.mentions)
    k=st.columns(4)
    ui.stat(k[0],"Brand health",f"{r.health}/100")
    ui.stat(k[1],"Mentions",len(r.mentions))
    ui.stat(k[2],"Positive share",f"{positive/len(r.mentions):.0%}")
    ui.stat(k[3],"High risk",high)
    t1,t2,t3=st.tabs(["Overview","Mentions","Benchmark"])
    with t1:
        ui.card("Executive summary",f"<p>{html.escape(r.summary)}</p>",accent=True)
        ui.card("Recommended actions","<ul>"+"".join(f"<li>{html.escape(a)}</li>" for a in r.actions)+"</ul>")
        st.subheader("Sentiment by source")
        for p,items in r.by_platform.items():
            ui.sentiment_bar(PLATFORMS[p],sum(m.label=="pos" for m in items),sum(m.label=="neu" for m in items),sum(m.label=="neg" for m in items),f"{len(items)} items")
        out=io.StringIO(); writer=csv.writer(out)
        writer.writerow(["source","title","sentiment","label","risk","topics"])
        for m in r.mentions: writer.writerow([PLATFORMS[m.platform],m.title,f"{m.sentiment:.2f}",m.label,m.risk,"|".join(m.topics)])
        safe=re.sub(r"[^A-Za-z0-9_-]+","_",r.brand).strip("_") or "brand"
        st.download_button("Download CSV",out.getvalue(),f"{safe}_mentions.csv","text/csv")
        report=f"# {r.brand} brand report\n\nHealth: {r.health}/100\n\n{r.summary}\n\n## Actions\n"+"\n".join(f"- {a}" for a in r.actions)
        st.download_button("Download report",report,f"{safe}_report.md","text/markdown")
    with t2:
        sources=st.multiselect("Source filter",list(r.by_platform),default=list(r.by_platform),format_func=PLATFORMS.get)
        sentiments=st.multiselect("Sentiment filter",["pos","neu","neg"],default=["pos","neu","neg"])
        risks=st.multiselect("Risk filter",["low","medium","high"],default=["low","medium","high"])
        for m in r.mentions:
            if m.platform in sources and m.label in sentiments and m.risk in risks:
                with st.expander(m.title):
                    st.write(f"Sentiment: {m.label} ({m.sentiment:+.2f}) · Risk: {m.risk}")
                    st.write("Topics: "+", ".join(m.topics))
                    for bullet in m.bullets: st.write("• "+bullet)
                    if m.url.startswith(("https://","http://")): st.link_button("Open source",m.url)
    with t3:
        if not r.competitors: st.info("Add competitors in the sidebar and run analysis again.")
        else:
            rows=[{"name":r.brand,"mentions":len(r.mentions),"sentiment":sum(m.sentiment for m in r.mentions)/len(r.mentions)}]+r.competitors
            total=sum(x["mentions"] for x in rows)
            st.subheader("Share of voice")
            for x in rows: ui.value_bar(x["name"],x["mentions"]/total*100,f'{x["mentions"]/total:.0%}')
            st.subheader("Average sentiment")
            for x in rows: ui.value_bar(x["name"],(x["sentiment"]+1)*50,f'{x["sentiment"]:+.2f}')
