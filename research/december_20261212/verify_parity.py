import json,os,subprocess,tempfile,random
from pathlib import Path
from string import ascii_uppercase as ABC
os.chdir(Path(__file__).resolve().parent)
def verify(exe,c):
    return json.loads(subprocess.check_output([exe],input=c+'\n',text=True))
def main():
    assert __debug__
    with tempfile.TemporaryDirectory() as td:
        exe=Path(td)/'verify'
        subprocess.run([os.environ.get('CXX','c++'),'-O3','-std=c++17','-Wall','verify_field.cpp','-o',exe],check=True)
        # A separate synthetic affine key, including a nonzero additive bias.
        r=random.Random(93213)
        msg=r.choices(ABC,k=97)
        msg[21:34]='EASTNORTHEAST'; msg[63:74]='BERLINCLOCK'
        s=[2,4,1,10,3]
        while len(s)<97:s.append((3+5*s[-1]+2*s[-3]+8*s[-5])%13)
        ct=''.join(ABC[(5*ABC.index(v)+2*s[i]+i%2)%26] for i,v in enumerate(msg))
        plant=verify(exe,ct)
        assert plant['solvable_systems'][1]>0
        raw=json.load(open('results/parity.json'))
        out={}
        for name in ['uniform5','shuffle1','K4']:
            c=next(t['cipher'] for t in json.load(open('inputs/cases.json'))['cases'] if t['id']==name)
            check=verify(exe,c)
            assert check['coefficient_vectors']==13**5
            expected=[len(raw['cases'][name][a+'/'+str(b)]['consistent_mod13_taps'])
                      for a in ['STD','KA'] for b in [0,1,-1]]
            assert check['solvable_systems']==expected
            out[name]=check
        print(json.dumps(dict(order=['STD/0','STD/1','STD/-1','KA/0','KA/1','KA/-1'],
                              independent_plant=plant,checks=out),indent=2))
if __name__=='__main__':main()
