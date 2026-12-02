import backend

def settings(**changes):
    data={"brand":"ExampleCo","n":15,"platforms":["linkedin","x","web"],"days":30,"competitors":["RivalOne"]}
    data.update(changes)
    return data

def test_demo_count_and_report():
    report=backend.run_analysis(settings())
    assert len(report.mentions)==15
    assert report.brand=="ExampleCo"
    assert report.demo is True

def test_sentiment_and_risk_ranges():
    report=backend.run_analysis(settings(n=10))
    assert all(-1<=m.sentiment<=1 for m in report.mentions)
    assert all(m.risk in {"low","medium","high"} for m in report.mentions)

def test_demo_is_repeatable():
    a=backend.run_analysis(settings())
    b=backend.run_analysis(settings())
    assert [(m.title,m.sentiment) for m in a.mentions]==[(m.title,m.sentiment) for m in b.mentions]

def test_competitor_names():
    report=backend.run_analysis(settings())
    assert report.competitors[0]["name"]=="RivalOne"
