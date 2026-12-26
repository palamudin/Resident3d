"""Remove work whose coefficients are exactly zero on the folded blade."""
import json


def apply(s):
    idx=s.index('const shader=')+len('const shader=')
    w,n=json.JSONDecoder().raw_decode(s[idx:])
    assert 'fn useResident21()' in w
    # Every effect of bent is multiplied by s or s*s, including the
    # normal tilt. Habitat, flattening, pigment and rib direction still
    # affect the root and must stay outside the branch.
    v=w.index('@vertex fn grassVS(')
    i=w.index(' let time=C.eye.w;',v)
    j=w.index(' let curve=bent*s*s*plant;',i)
    wind=w[i:j]
    habitat=next(line for line in wind.splitlines() if line.startswith(' let habitat='))
    assert wind.count(' let bent=')==1
    wind=wind.replace(habitat+'\n','').replace(' let bent=', ' bent=')
    w=w[:i]+habitat+'''
 // Three base vertices share zero wind weight and zero tip tilt.
 var bent=vec2f(0.);
 if(!useResident21()||v>=3u){
'''+''.join(' '+line+'\n' for line in wind.splitlines())+' }\n'+w[j:]
    # The direct term multiplies every diffuse, refracted and specular
    # contribution below. Leave derivative-based edge filtering, ambient
    # scattering, ground bounce, snow and fog live even in total shade.
    f=w.index('@fragment fn grassFS(')
    i=w.index(' let nl=dot(n,sun);',f)
    j=w.index(' let straw=vec3f(',i)
    lit=w[i:j]
    assert 'let direct=C.beam.rgb*vis' in lit and 'fwidth(' not in lit
    w=w[:i]+''' if(!useResident21()||vis!=0.){
'''+''.join(' '+line+'\n' for line in lit.splitlines())+' }\n'+w[j:]
    return s[:idx]+json.dumps(w,ensure_ascii=False)+s[idx+n:]
