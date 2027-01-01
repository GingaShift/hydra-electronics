import re
def parse(p):
    s=open(p,encoding='utf8').read()
    tok=re.compile(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)')
    st=[[]]
    for m in tok.finditer(s):
        if m.group(2)=='(' : st.append([])
        elif m.group(2)==')': x=st.pop(); st[-1].append(x)
        else: st[-1].append(m.group(1) if m.group(1) is not None else m.group(3))
    return st[0][0]
def get(n,k): 
    for c in n:
        if isinstance(c,list) and c and c[0]==k: return c
def all_(n,k): return [c for c in n if isinstance(c,list) and c and c[0]==k]
