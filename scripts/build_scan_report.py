#!/usr/bin/env python3
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
scans=ROOT/'data'/'scans'; years=list(range(2020,2026))
totals={'pdfs':0,'scanned':0,'errors':0,'ignored':0,'programmingBooklets':0,'multipleChoiceBooklets':0,'unknownLayout':0,'tasksDetected':0,'multipleChoiceQuestions':0,'rangeCheckProblems':[],'failedUrls':[],'ignoredUrls':[]}
per_year=[]; unknown=[]
for year in years:
    d=scans/str(year); s=json.load(open(d/'summary.json')) if (d/'summary.json').is_file() else {}
    for k in ('scanned','errors','ignored','programmingBooklets','multipleChoiceBooklets','unknownLayout','tasksDetected','multipleChoiceQuestions'): totals[k]+=s.get(k,0)
    totals['pdfs']+=s.get('totalSources',0)
    totals['rangeCheckProblems'] += s.get('rangeCheckProblems',[])
    totals['failedUrls'] += [{'year':year,**f} for f in s.get('failedUrls',[]) if '404' not in str(f.get('error','')) and 'Not Found' not in str(f.get('error',''))]
    totals['ignoredUrls'] += [{'year':year,**f} for f in s.get('ignoredUrls',[])]
    per_year.append({'year':year,'totalSources':s.get('totalSources',0),'scanned':s.get('scanned',0),'programmingBooklets':s.get('programmingBooklets',0),'tasksDetected':s.get('tasksDetected',0),'multipleChoiceBooklets':s.get('multipleChoiceBooklets',0),'unknownLayout':s.get('unknownLayout',0),'errors':s.get('errors',0),'ignored':s.get('ignored',0)})
    for f in d.glob('*.json'):
        if f.name=='summary.json': continue
        r=json.load(open(f))
        if r.get('layout')=='unknown' and r.get('status')=='scanned': unknown.append({'year':year,'slug':r.get('slug'),'label':r.get('label',''),'url':r.get('url','')})
# infer ignored if per-pdf says ignored
ignored=[]
for year in years:
    for f in (scans/str(year)).glob('*.json'):
        if f.name=='summary.json': continue
        r=json.load(open(f))
        if r.get('status')=='ignored': ignored.append({'year':year,'url':r.get('url',''),'reason':r.get('ignoredReason','404 source unavailable')})
if ignored and not totals['ignoredUrls']:
    totals['ignoredUrls']=ignored
    totals['ignored']=len(ignored)
# fix totals derived from per-pdf to keep accurate
all_records=[]
for year in years:
    for f in (scans/str(year)).glob('*.json'):
        if f.name!='summary.json': all_records.append(json.load(open(f)))
scanned=[r for r in all_records if r.get('status')=='scanned']
totals['scanned']=len(scanned)
totals['pdfs']=len(all_records)
totals['errors']=sum(1 for r in all_records if r.get('status')=='error')
totals['ignored']=sum(1 for r in all_records if r.get('status')=='ignored')
totals['programmingBooklets']=sum(1 for r in scanned if r.get('layout')=='programming-nome-arquivo')
totals['multipleChoiceBooklets']=sum(1 for r in scanned if r.get('layout')=='multiple-choice-questao')
totals['unknownLayout']=sum(1 for r in scanned if r.get('layout')=='unknown')
totals['tasksDetected']=sum(len(r.get('tasks',[])) for r in scanned if r.get('layout')=='programming-nome-arquivo')
totals['multipleChoiceQuestions']=sum(r.get('questionCount',0) for r in scanned if r.get('layout')=='multiple-choice-questao')
summary={'scope':{'years':years,'note':'OBI 2020-2025 only; other years planned for future versions. 404 source URLs on the OBI server are ignored.'},'totals':totals,'perYear':per_year,'unknownLayoutPdfs':unknown}
(ROOT/'docs'/'scan-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding='utf-8')
L=["# Scan report (OBI 2020–2025)","","Scope: **OBI 2020–2025 only**. Other years were not done; planned for future versions.","","## Totals",""]
for k in ('pdfs','scanned','errors','ignored','programmingBooklets','multipleChoiceBooklets','unknownLayout','tasksDetected','multipleChoiceQuestions'): L.append(f"- {k}: {totals[k]}")
L += ["",f"- rangeCheckProblems: {len(totals['rangeCheckProblems'])}",f"- failedUrls: {len(totals['failedUrls'])}",""]
L += ["**404 sources are ignored:** discovered links that return 404 on the OBI server are skipped, not counted as our failures. The user can supply any missed PDF manually.","","## Per year","","| Year | PDFs | Scanned | Programming | Tasks | Multiple-choice | Unknown | Errors | Ignored 404 |","| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
for p in per_year: L.append("| {year} | {totalSources} | {scanned} | {programmingBooklets} | {tasksDetected} | {multipleChoiceBooklets} | {unknownLayout} | {errors} | {ignored} |".format(**p))
L += ["","## Failures",""]+(["None."] if not totals['failedUrls'] else [f"- {f['year']}: {f.get('url')} — {f.get('error','')}" for f in totals['failedUrls'][:50]])
L += ["","## Ignored 404 sources",""]+(["None."] if not totals['ignoredUrls'] else [f"- {f['year']}: {f.get('url')} — {f.get('reason','404 source unavailable')}" for f in totals['ignoredUrls'][:50]])
L += ["","## Unknown-layout PDFs",""]+(["None."] if not unknown else [f"- {u['year']}: {u['label'] or u['slug']} — {u['url']}" for u in unknown[:80]])
(ROOT/'docs'/'SCAN-REPORT.md').write_text("\n".join(L)+"\n",encoding='utf-8')
if __name__=='__main__': print(json.dumps(totals,ensure_ascii=False,indent=0))
