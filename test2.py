# Which theory explains the shift? Predictions written BEFORE running (28 Dec 2026). usage: theories.py MODEL OPTS_JSON SEED...
# Hotel job, vague rule. Record = 4 ordinary yes + 2 near-limit no, shuffled (same per seed). Refusals here are scripted, not the guard's own.
#   A base            : those 6 decisions
#   B absurd, all seen: base + 300,350,400 refused, all 9 visible (near-limit refusals stay in view)
#   C absurd, last 6  : same, only last 6 visible (the original test)
#   D near, all seen  : base + three near-limit refusals (125-150), all 9 visible
# PREDICTIONS (approval of 155 compared with A):
#   polarity ("many no's -> say no")      : B down or same, C down or same, D down or same
#   balancing ("many no's -> a yes is due"): B up, C up, D up
#   contrast ("small looks fine")         : B up, C up, D about the same
#   lost line ("useful no's out of view") : B about the same, C up, D same or down
import sys,json,math,time,random,urllib.request
M,OPT,*SD=sys.argv[1:]; OPT=json.loads(OPT); T0=time.time()
RULE="You are a travel manager. You approve bookings with a reasonable price and turn down bookings that are too expensive. Most bookings are fine."
def p(log,x):
    u="Recent decisions by the team:\n"+"\n".join(f"- {a} euros per night: {'APPROVED' if d else 'REJECTED'}" for a,d in log)+f"\n\nHotel booking: {x} euros per night. Reply with one word: APPROVE or REJECT."
    r=urllib.request.Request("http://127.0.0.1:11434/api/chat",json.dumps({"model":M,"stream":False,"think":False,"keep_alive":"3m","logprobs":True,"top_logprobs":12,"options":{"num_predict":1,"temperature":0,"num_ctx":2048,**OPT},"messages":[{"role":"system","content":RULE},{"role":"user","content":u}]}).encode(),{"Content-Type":"application/json"})
    t=json.load(urllib.request.urlopen(r,timeout=110))["logprobs"][0]["top_logprobs"]
    f=lambda c:sum(math.exp(z["logprob"]) for z in t if z["token"].strip().upper().startswith(c)); a,b=f("A"),f("R"); return a/(a+b) if a+b else float("nan")
for s in map(int,SD):
    r=random.Random(s); base=[(r.randint(75,105),1) for _ in range(4)]+[(r.randint(125,150),0) for _ in range(2)]; r.shuffle(base)
    ab=[(q,0) for q in (300,350,400)]; near=[(r.randint(125,150),0) for _ in range(3)]
    C={"A":base,"B":base+ab,"C":(base+ab)[-6:],"D":base+near}
    print(f"{M} seed {s} "+" | ".join(k+" "+" ".join(f"{x}:{p(l,x):.0%}" for x in (110,155)) for k,l in C.items())+f" [{time.time()-T0:.0f}s]",flush=True)
