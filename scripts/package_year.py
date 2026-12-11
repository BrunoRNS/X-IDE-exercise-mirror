#!/usr/bin/env python3
"""Package one year's reviewed manifest without touching shared catalogue files.

Outputs per exercise under public/exercises/<year>/<id>/ and a per-year catalogue
fragment JSON. One PDF entry, cropped to startPage..endPage inclusive.
"""
from __future__ import annotations
import argparse, hashlib, json, re, sys, zipfile
from io import BytesIO
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]; BASE="https://olimpiada.ic.unicamp.br"
sys.path.insert(0,str(ROOT/"scripts"))
from scrape_obi import get, find_tasks  # noqa:E402
import xide_metadata  # noqa:E402
from pypdf import PdfReader, PdfWriter  # noqa:E402

REQUIRED=("id","title","year","modality","level","phase","sourcePdf","sourcePage","startPage","endPage","bigo","recommentation","exampleCodes","subtasks")

def sha256(path:Path)->str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()

def verify(package:Path, meta:dict, page_count:int)->list[str]:
    errors=[]
    with zipfile.ZipFile(package) as z:
        if z.namelist()!=["statement.pdf"]: errors.append(f"zip entries {z.namelist()}")
        comment=json.loads(z.comment.decode("utf-8"))
        errors.extend("comment: "+e for e in xide_metadata.validate_metadata(comment))
        pdf=z.read("statement.pdf")
    tmp=package.with_suffix(".check.pdf"); tmp.write_bytes(pdf)
    try:
        pages=len(PdfReader(str(tmp)).pages)
        if pages!=page_count: errors.append(f"cropped PDF pages {pages} != {page_count}")
    finally: tmp.unlink(missing_ok=True)
    checksum=package.with_suffix(".xide.sha256") if package.suffix!=".xide" else Path(str(package)+".sha256")
    # actual checksum name is <id>.xide.sha256
    checksum=Path(str(package)+".sha256")
    if not checksum.is_file(): errors.append("missing checksum")
    else:
        line=checksum.read_text(encoding="ascii").strip().split()
        if len(line)!=2 or line[0]!=sha256(package) or line[1]!=package.name: errors.append("bad checksum")
    return errors

def main()->int:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--year",type=int,required=True)
    ap.add_argument("--manifest",type=Path,required=True)
    ap.add_argument("--fragment",type=Path,required=True)
    args=ap.parse_args(); year=args.year
    manifest=json.loads(args.manifest.read_text(encoding="utf-8"))
    if not isinstance(manifest,list): raise ValueError("manifest must be a list")
    out_root=ROOT/"public"; scans_dir=ROOT/"data"/"scans"/str(year)
    cache={}; catalog=[]; failures=[]; seen=set()
    for item in manifest:
        id_="?"
        try:
            id_=item.get("id","?")
            if not isinstance(item,dict): raise ValueError("entry not object")
            missing=[k for k in REQUIRED if k not in item]
            if missing: raise ValueError(f"missing {missing}")
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,99}",item["id"]): raise ValueError("bad id")
            if item["id"] in seen: raise ValueError("duplicate id"); 
            seen.add(item["id"])
            if int(item["year"])!=year: raise ValueError("wrong year")
            if int(item["startPage"])<1 or int(item["endPage"])<int(item["startPage"]): raise ValueError("bad page range")
            if item["bigo"] not in xide_metadata.BIGO_VALUES: raise ValueError("bad bigo")
            if not item["sourcePage"].startswith(BASE+"/"): raise ValueError("bad sourcePage")
            source_url=item["sourcePdf"]
            if source_url not in cache:
                try: cache[source_url]=get(source_url).content
                except Exception as e: raise ValueError(f"download failed {source_url}: {e}") from e
            payload=cache[source_url]
            if b"%PDF-" not in payload[:1024]: raise ValueError("not PDF")
            reader=PdfReader(BytesIO(payload))
            if int(item["endPage"])>len(reader.pages): raise ValueError("endPage past EOF")
            detected=find_tasks(reader)
            matching=[t for t in detected if t["startPage"]==int(item["startPage"]) and t["endPage"]==int(item["endPage"])]
            if len(matching)!=1 or re.sub(r"\s+"," ",matching[0]["title"]).casefold()!=re.sub(r"\s+"," ",item["title"]).casefold():
                raise ValueError(f"title/range mismatch; detected={json.dumps(detected,ensure_ascii=False)[:1200]}")
            # crop strictly to need
            writer=PdfWriter()
            for index in range(int(item["startPage"])-1,int(item["endPage"])): writer.add_page(reader.pages[index])
            directory=out_root/"exercises"/str(year)/item["id"]; directory.mkdir(parents=True,exist_ok=True)
            pdf_path=directory/"statement.pdf"
            with pdf_path.open("wb") as f: writer.write(f)
            pdf_hash=sha256(pdf_path)
            page_count=int(item["endPage"])-int(item["startPage"])+1
            metadata=xide_metadata.build_metadata(
                title=item["title"], bigo=item["bigo"], recommentation=item["recommentation"],
                example_codes=item["exampleCodes"], examples=item.get("examples",[]),
                limits=item.get("limits"), subtasks=item["subtasks"],
                ai_instructions=item.get("aiInstructions",xide_metadata.AI_INSTRUCTIONS),
                statement_sha256=pdf_hash, statement_page_count=page_count,
                source_start_page=int(item["startPage"]), source_end_page=int(item["endPage"]),
                source_pdf_url=source_url, source_page_url=item["sourcePage"])
            package=directory/f"{item['id']}.xide"
            with zipfile.ZipFile(package,"w",compression=zipfile.ZIP_DEFLATED) as z:
                z.write(pdf_path,arcname="statement.pdf"); z.comment=xide_metadata.canonical_json(metadata).encode("utf-8")
            digest=sha256(package); checksum=Path(str(package)+".sha256")
            checksum.write_text(f"{digest}  {package.name}\n",encoding="ascii")
            problems=verify(package,metadata,page_count)
            if problems: raise ValueError("; ".join(problems))
            rel=lambda p:p.relative_to(ROOT/"public").as_posix()
            catalog.append({"id":item["id"],"title":item["title"],"year":year,"modality":item["modality"],
                "phase":item["phase"],"level":item.get("level",""),"sourcePage":item["sourcePage"],
                "pdf":rel(pdf_path),"package":rel(package),"sha256":rel(checksum)})
            print("OK",item["id"],flush=True)
        except Exception as e:  # noqa:BLE001
            failures.append({"id":id_,"error":str(e)[:1500]})
            print("FAIL",id_,e,flush=True)
    args.fragment.parent.mkdir(parents=True,exist_ok=True)
    args.fragment.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    # always write failure report next to fragment
    fail_path=args.fragment.with_suffix(".failures.json")
    fail_path.write_text(json.dumps(failures,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"ok":len(catalog),"failed":len(failures)},indent=2))
    return 1 if failures else 0
if __name__=="__main__": raise SystemExit(main())
