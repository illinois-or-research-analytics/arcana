import random, subprocess, csv, itertools

class DiGraph:
    def __init__(s): s.n=set(); s.e=set()
    def add_nodes_from(s,x): s.n|=set(x)
    def add_edge(s,a,b): s.e.add((a,b))
    def has_edge(s,a,b): return (a,b) in s.e
    def edges(s): return s.e
    def __iter__(s): return iter(sorted(s.n))
def triad_type(G,tri):
    mut=[];arc=[]
    for a,b in itertools.combinations(tri,2):
        f,r=G.has_edge(a,b),G.has_edge(b,a)
        if f and r: mut.append((a,b))
        elif f: arc.append((a,b))
        elif r: arc.append((b,a))
    M,A=len(mut),len(arc); c=f"{M}{A}{3-M-A}"
    tails=[x for x,_ in arc]; heads=[y for _,y in arc]
    two_out=len(set(tails))<len(tails); two_in=len(set(heads))<len(heads)
    if c=="021": return "021D" if two_out else "021U" if two_in else "021C"
    if c=="111": return "111D" if arc[0][1] in mut[0] else "111U"
    if c=="030": return "030T" if two_out else "030C"
    if c=="120": return "120D" if two_out else "120U" if two_in else "120C"
    return {"201":"201","210":"210","300":"300"}.get(c,c)
TOT="021D,021U,021C,111D,111U,030T,030C,201,120D,120U,120C,210,300".split(',')
def role(G,v,a,b):
    t=triad_type(G,(v,a,b))
    if t[:3] in ('003','012','102'): return None
    i=o=m=0
    for x in (a,b):
        f,r=G.has_edge(v,x),G.has_edge(x,v)
        if f and r:m+=1
        elif f:o+=1
        elif r:i+=1
    return t,(m,i,o)
# orbit column -> (type, (mutual, in, out))
R={"021D_hub":("021D",(0,0,2)),"021D_leaf":("021D",(0,1,0)),"021U_hub":("021U",(0,2,0)),"021U_leaf":("021U",(0,0,1)),
"021C_mid":("021C",(0,1,1)),"021C_src":("021C",(0,0,1)),"021C_sink":("021C",(0,1,0)),
"111D_mut_in":("111D",(1,1,0)),"111D_mut":("111D",(1,0,0)),"111D_src":("111D",(0,0,1)),
"111U_mut_out":("111U",(1,0,1)),"111U_mut":("111U",(1,0,0)),"111U_sink":("111U",(0,1,0)),
"201_hub":("201",(2,0,0)),"201_leaf":("201",(1,0,0)),
"030T_src":("030T",(0,0,2)),"030T_mid":("030T",(0,1,1)),"030T_sink":("030T",(0,2,0)),"030C_cycle":("030C",(0,1,1)),
"120D_sink":("120D",(1,1,0)),"120D_src":("120D",(0,0,2)),"120U_src":("120U",(1,0,1)),"120U_sink":("120U",(0,2,0)),
"120C_mut_out":("120C",(1,0,1)),"120C_mut_in":("120C",(1,1,0)),"120C_asym":("120C",(0,1,1)),
"210_mut2":("210",(2,0,0)),"210_mut_out":("210",(1,0,1)),"210_mut_in":("210",(1,1,0)),"300_clique":("300",(2,0,0))}
inv={v:k for k,v in R.items()}
def truth(G):
    T={v:{k:0 for k in TOT+list(R)} for v in G}
    for tri in itertools.combinations(G,3):
        for v in tri:
            r=role(G,v,*[x for x in tri if x!=v])
            if r: T[v][r[0]]+=1; T[v][inv[r]]+=1
    return T
for label,dag in (("DAG",True),("with reciprocal edges",False)):
    res={b:[0,0,set()] for b in ("node_triad_features",)}
    for seed in range(30):
        rng=random.Random(seed); n=30
        ids=list(range(n)); rng.shuffle(ids)
        G=DiGraph(); G.add_nodes_from(range(n))
        for i in range(n):
            for j in range(n):
                if i!=j and (not dag or i>j) and rng.random()<(0.2 if dag else 0.15): G.add_edge(i,j)
        open('n.csv','w').write("node_id\n"+"".join(f"{v}\n" for v in ids))
        open('e.csv','w').write("src,dst\n"+"".join(f"{a},{b}\n" for a,b in G.edges()))
        T=truth(G)
        for b in res:
            subprocess.run(['./'+b,'n.csv','e.csv','o.csv'],check=True,capture_output=True)
            for row in csv.DictReader(open('o.csv')):
                # header repeats no names: totals and orbit columns are distinct
                v=int(row['node_id'])
                for k,val in T[v].items():
                    res[b][1]+=1
                    if int(row[k])!=val: res[b][0]+=1; res[b][2].add(k)
    for b,(bad,tot,cols) in res.items():
        print(label,b,f"{bad}/{tot} wrong",sorted(cols))
