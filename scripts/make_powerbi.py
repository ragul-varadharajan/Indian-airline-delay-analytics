"""Writes the Power BI project (PBIP): semantic model (TMDL) and two report pages."""
import json, pathlib, shutil
root = pathlib.Path(__file__).resolve().parents[1] / "powerbi"
N = "IndiaAirDelays"
RAW = "https://raw.githubusercontent.com/ragul-varadharajan/Indian-airline-delay-analytics/main/data/clean/"
S = "https://developer.microsoft.com/json-schemas/fabric/"
def w(path, content):
    p = root / path; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content if isinstance(content, str) else json.dumps(content, indent=2))
shutil.rmtree(root, ignore_errors=True)

w(f"{N}.pbip", {"$schema": S+"pbip/pbipProperties/1.0.0/schema.json", "version": "1.0",
                "artifacts": [{"report": {"path": f"{N}.Report"}}], "settings": {"enableAutoRecovery": True}})
m, r = f"{N}.SemanticModel", f"{N}.Report"
w(f"{m}/definition.pbism", {"version": "4.2", "settings": {}})
w(f"{m}/definition/database.tmdl", "database\n\tcompatibilityLevel: 1567\n")
w(f"{m}/definition/model.tmdl", "model Model\n\tculture: en-GB\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n")

TYPES = {"d": ("dateTime", "type date"), "s": ("string", "type text"), "n": ("double", "type number")}
def table(name, cols, measures):
    out = [f"table {name}\n"]
    for mname, dax, fmt in measures:
        out.append(f"\tmeasure '{mname}' = {dax}\n\t\tformatString: {fmt}\n")
    for c, t in cols:
        out.append(f"\tcolumn {c}\n\t\tdataType: {TYPES[t][0]}\n\t\tsummarizeBy: none\n\t\tsourceColumn: {c}\n")
    types = ", ".join(f'{{"{c}", {TYPES[t][1]}}}' for c, t in cols)
    out.append(f"""\tpartition {name} = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = Csv.Document(Web.Contents("{RAW}{name}.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
\t\t\t\t    Headers = Table.PromoteHeaders(Source),
\t\t\t\t    Typed = Table.TransformColumnTypes(Headers, {{{types}}}, "en-US")
\t\t\t\tin
\t\t\t\t    Typed
""")
    w(f"{m}/definition/tables/{name}.tmdl", "\n".join(out))

table("airline_month", [("month","d"),("airline","s"),("otp_pct","n"),("cancel_pct","n"),("complaints_per_10k","n"),("market_share_pct","n")],
      [("On-time %", "AVERAGE(airline_month[otp_pct])", "0.0"), ("Cancellation %", "AVERAGE(airline_month[cancel_pct])", "0.00"),
       ("Complaints per 10k", "AVERAGE(airline_month[complaints_per_10k])", "0.00"), ("Market share %", "AVERAGE(airline_month[market_share_pct])", "0.0")])
table("airport_month", [("month","d"),("airport","s"),("airline","s"),("otp_pct","n")],
      [("Airport on-time %", "AVERAGE(airport_month[otp_pct])", "0.0")])
table("delay_reason", [("month","d"),("reason","s"),("share_pct","n")],
      [("Delay share %", "AVERAGE(delay_reason[share_pct])", "0.0")])

def col(t, c): return {"field": {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}, "queryRef": f"{t}.{c}"}
def mea(t, c): return {"field": {"Measure": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}, "queryRef": f"{t}.{c}"}
def lit(v): return {"expr": {"Literal": {"Value": v}}}
def visual(page, name, kind, x, y, wd, ht, title, roles):
    w(f"{r}/definition/pages/{page}/visuals/{name}/visual.json", {
        "$schema": S+"item/report/definition/visualContainer/1.0.0/schema.json", "name": name,
        "position": {"x": x, "y": y, "width": wd, "height": ht, "z": 0, "tabOrder": 0},
        "visual": {"visualType": kind,
                   "query": {"queryState": {k: {"projections": v} for k, v in roles.items()}},
                   "visualContainerObjects": {"title": [{"properties": {"show": lit("true"), "text": lit(f"'{title}'"), "fontColor": {"solid": {"color": lit("'#333333'")}}}}]}}})

w(f"{r}/definition.pbir", {"$schema": S+"item/report/definitionProperties/2.0.0/schema.json", "version": "4.0",
                           "datasetReference": {"byPath": {"path": f"../{m}"}}})
w(f"{r}/definition/version.json", {"$schema": S+"item/report/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
w(f"{r}/definition/report.json", {"$schema": S+"item/report/definition/report/1.0.0/schema.json", "themeCollection": {}, "layoutOptimization": "None"})
pages = [("overview", "Airline performance"), ("causes", "Airports and delay causes")]
w(f"{r}/definition/pages/pages.json", {"$schema": S+"item/report/definition/pagesMetadata/1.0.0/schema.json",
                                       "pageOrder": [p for p, _ in pages], "activePageName": "overview"})
for p, title in pages:
    w(f"{r}/definition/pages/{p}/page.json", {"$schema": S+"item/report/definition/page/1.0.0/schema.json",
        "name": p, "displayName": title, "displayOption": "FitToPage", "width": 1280, "height": 720})

a = "airline_month"
visual("overview","yearslicer","slicer",20,10,400,90,"Date range",{"Values":[col(a,"month")]})
visual("overview","cardotp","card",440,10,260,90,"Average on-time %",{"Values":[mea(a,"On-time %")]})
visual("overview","cardcancel","card",720,10,260,90,"Average cancellation %",{"Values":[mea(a,"Cancellation %")]})
visual("overview","cardcomplaint","card",1000,10,260,90,"Complaints per 10k passengers",{"Values":[mea(a,"Complaints per 10k")]})
visual("overview","trend","lineChart",20,115,1240,300,"Monthly on-time % by airline",{"Category":[col(a,"month")],"Series":[col(a,"airline")],"Y":[mea(a,"On-time %")]})
visual("overview","otpbar","clusteredBarChart",20,430,610,280,"On-time % by airline",{"Category":[col(a,"airline")],"Y":[mea(a,"On-time %")]})
visual("overview","cancelbar","clusteredBarChart",650,430,610,280,"Cancellation % by airline",{"Category":[col(a,"airline")],"Y":[mea(a,"Cancellation %")]})
visual("causes","airportbar","clusteredBarChart",20,20,610,680,"On-time % by airport",{"Category":[col("airport_month","airport")],"Y":[mea("airport_month","Airport on-time %")]})
visual("causes","reasonbar","clusteredBarChart",650,20,610,330,"Why flights are delayed (% share)",{"Category":[col("delay_reason","reason")],"Y":[mea("delay_reason","Delay share %")]})
visual("causes","matrix","pivotTable",650,370,610,330,"Airline on-time % at each airport",{"Rows":[col("airport_month","airline")],"Columns":[col("airport_month","airport")],"Values":[mea("airport_month","Airport on-time %")]})
