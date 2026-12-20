import sys
from nist_qa.config import T3,guard,save,check,digest,ROOT
from nist_qa.agent.related import related
from nist_qa.agent.revised import Filtered
from nist_qa.agent.tools import Toolbox
from nist_qa.retrieval.structured import ControlLookup
from nist_qa.retrieval.sparse import load_sparse_index

guard()
dest=T3/sys.argv[1]/"supplement_section.json"
check(not dest.exists(),"Preserve example")
tools=Toolbox(sparse=load_sparse_index(),dense=object(),lookup=ControlLookup())
x=related("What is the first related control listed under AU-2, and what is its heading?",Filtered(tools))
x["source"]=digest((ROOT/"src/nist_qa/agent/related.py").read_bytes())
save(dest,x)
print(x["answer"],x["citations"])
