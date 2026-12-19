import json, sys
from pathlib import Path
def validate(root):
    seen = set()
    count = 0
    files = sorted(Path(root).rglob("*.jsonl"))
    if not files:
        raise ValueError("No JSONL files")
    for file in files:
        for i,line in enumerate(file.read_text(encoding="utf-8").splitlines(),1):
            if not line.strip(): continue
            x=json.loads(line)
            for key in ("id","domain","canonical","source","review_status"):
                if not isinstance(x.get(key),str) or not x[key].strip():
                    raise ValueError(f"{file}:{i}: invalid {key}")
            if x["id"] in seen: raise ValueError("Duplicate ID: "+x["id"])
            seen.add(x["id"])
            if not isinstance(x.get("aliases"),list) or any(not isinstance(a,str) or not a.strip() for a in x["aliases"]):
                raise ValueError("Invalid aliases")
            if x["review_status"] not in ("pending","approved"): raise ValueError("Invalid status")
            count+=1
    return count
if __name__=="__main__":
    print(f"Validated {validate(sys.argv[1] if len(sys.argv)>1 else 'data')} entries")
