"""Brand monitoring demo backend. All generated records are synthetic."""
import hashlib
import random
from dataclasses import dataclass, field
import os

PLATFORMS = {"linkedin":"LinkedIn", "x":"X / Twitter", "web":"Web", "news":"News", "reddit":"Reddit"}
STEPS = ["Prepare sample mentions", "Score sentiment and risk", "Compare competitors", "Build report"]

@dataclass
class Mention:
    platform: str
    title: str
    bullets: list
    sentiment: float
    topics: list
    risk: str
    url: str = ""
    @property
    def label(self):
        return "pos" if self.sentiment > .25 else "neg" if self.sentiment < -.25 else "neu"

@dataclass
class Report:
    brand: str
    days: int
    mentions: list
    competitors: list
    summary: str
    actions: list
    health: int
    demo: bool = True
    error: str = ""
    by_platform: dict = field(default_factory=dict)

SAMPLES = {
 "linkedin":[("Product update announced",.7,["product","community"],"low"),("Questions about company policy",-.4,["policy","trust"],"medium"),("Hiring and culture spotlight",.6,["culture","hiring"],"low")],
 "x":[("Users praise the latest release",.7,["product"],"low"),("Users report service delays",-.7,["reliability","support"],"high"),("Pricing discussion gains attention",-.4,["pricing"],"medium")],
 "web":[("Independent product review",.5,["product","support"],"low"),("Documentation and integration guide",.2,["developer","docs"],"low"),("Security concern discussed",-.6,["security"],"high")],
 "news":[("Company announces a new partnership",.6,["partnership"],"low"),("Analysts discuss market competition",-.3,["competition"],"medium")],
 "reddit":[("Community shares useful workflows",.7,["community"],"low"),("Users discuss confusing licensing",-.4,["licensing"],"medium")]
}

def _demo(settings, on_step):
    rng = random.Random(int(hashlib.sha256(settings["brand"].lower().encode()).hexdigest(),16))
    sources = settings["platforms"] or ["web"]
    on_step(0)
    mentions=[]
    for i in range(settings["n"]):
        p=sources[i % len(sources)]
        title, score, topics, risk=rng.choice(SAMPLES[p])
        mentions.append(Mention(p, f'{settings["brand"]}: {title}', ["Illustrative sample record only.", "Not retrieved from a live platform."], max(-1,min(1,score+rng.uniform(-.1,.1))), topics, risk))
    on_step(1); on_step(2)
    competitors=[{"name":name,"mentions":max(1,int(settings["n"]*rng.uniform(.5,1.3))),"sentiment":rng.uniform(-.3,.6)} for name in settings["competitors"]]
    on_step(3)
    return mentions, competitors

def _run_live(settings, on_step):
    """Implement a provider here; must return (list[Mention], list[competitor dict])."""
    raise NotImplementedError("Live CrewAI/Bright Data provider is not configured.")

def run_analysis(settings, on_step=lambda i: None):
    error=""
    if os.getenv("BRAND_MONITOR_LIVE") == "1":
        try:
            mentions, competitors = _run_live(settings,on_step)
            demo=False
        except Exception as exc:
            error=str(exc)
            mentions, competitors = _demo(settings,on_step)
            demo=True
    else:
        mentions, competitors = _demo(settings,on_step)
        demo=True
    if not mentions:
        raise ValueError("No mentions were returned.")
    avg=sum(m.sentiment for m in mentions)/len(mentions)
    high=sum(m.risk=="high" for m in mentions)
    health=max(0,min(100,round(50+50*avg-6*high)))
    by_platform={}
    for mention in mentions:
        by_platform.setdefault(mention.platform,[]).append(mention)
    negatives={}
    for m in mentions:
        if m.sentiment < -.25:
            for topic in m.topics: negatives[topic]=negatives.get(topic,0)+1
    worst=sorted(negatives,key=negatives.get,reverse=True)[:2]
    tone="mostly positive" if avg>.25 else "mixed" if avg>-.1 else "leaning negative"
    summary=f'Across {len(mentions)} mentions in {len(by_platform)} sources, conversation about {settings["brand"]} is {tone} (average sentiment {avg:+.2f}).'
    if worst: summary += " Main friction points: "+", ".join(worst)+"."
    actions=[f"Review the high-risk {m.platform} item: {m.title}" for m in mentions if m.risk=="high"][:2]
    actions += [f"Publish clear guidance on {topic}." for topic in worst]
    if not actions: actions=["Keep monitoring weekly; no urgent action needed."]
    return Report(settings["brand"],settings["days"],mentions,competitors,summary,actions,health,demo,error,by_platform)
