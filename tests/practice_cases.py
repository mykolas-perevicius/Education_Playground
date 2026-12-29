"""Three alternatives plus each published solution, and four common mistakes per prompt."""

RIGHT = {
    "math": [
        "print(15+27,100-42,8*7,sep='\\n')",
        "for n in (15+27,100-42,8*7): print(n)",
        "print(27+15);print(100+(-42));print(7*8)",
    ],
    "stars": [
        "for i in range(1,6): print('*'*i)",
        "print('\\n'.join('*'*i for i in range(1,6)))",
        "s=''\nwhile len(s)<5:\n s+='*'\n print(s)",
    ],
    "types": [
        "print(int('100')+50)",
        "x=int('100'); x+=50; print(x)",
        "print(sum(map(int,['100','50'])))",
    ],
    "degrees": [
        "print(round((77-32)/1.8))",
        "print((77-32)*5//9)",
        "f=77; print((f-32)*5/9)",
    ],
    "parity": [
        "print('Odd!' if 17%2 else 'Even!')",
        "print(['Even!','Odd!'][17%2])",
        "n=17\nif n%2: print('Odd!')",
    ],
    "age": [
        "print('Teenager' if 13 <= 13 <= 19 else 'Adult')",
        "if 13 in range(13,20): print('Teenager')",
        "n=13\nif n<13: print('Child')\nelif n<20: print('Teenager')\nelse: print('Adult')",
    ],
    "grades": [
        "def grade(h): return h*10+40\nprint(grade(5))",
        "grade=lambda h: (h+4)*10\nprint(grade(5))",
        "def grade(n): return sum([10]*n,40)\nprint(grade(5))",
    ],
    "movies": [
        "def genre(t): return 'Comedy' if 'funny' in t else 'Drama'\nprint(genre('A funny spy'))",
        "genre=lambda s:['Drama','Comedy']['funny' in s]\nprint(genre('A funny spy'))",
        "def genre(s):\n if s.find('funny')<0: return 'Drama'\n return 'Comedy'\nprint(genre('A funny spy'))",
    ],
    "binary": [
        "print(format(25,'b'))",
        "print(f'{25:b}')",
        "print(bin(25).removeprefix('0b'))",
    ],
    "storage": [
        "print(3*1080*1920)",
        "pixels=1920*1080;print(pixels*3)",
        "import math;print(math.prod([1920,1080,3]))",
    ],
    "trim": [
        "print('  ORBIT  '.lower().strip())",
        "print('  ORBIT  '.split()[0].casefold())",
        "s='  ORBIT  ';print(s[2:-2].lower())",
    ],
    "word": [
        "print(len('planet'))",
        "print(sum(1 for c in 'planet'))",
        "n=0\nfor letter in 'planet': n+=1\nprint(n)",
    ],
    "first": [
        "print(['read','draw','play'][-3])",
        "a,*rest=['read','draw','play'];print(a)",
        "print(next(iter(['read','draw','play'])))",
    ],
    "append": [
        "print(*(['read','draw']+['walk']))",
        "t=['read','draw'];t+=['walk'];print(' '.join(t))",
        "t=['read','draw'];t.insert(2,'walk');print(*t)",
    ],
    "countdown": [
        "print(3,2,1,sep='\\n')",
        "for n in reversed(range(1,4)): print(n)",
        "i=3\nwhile i: print(i);i-=1",
    ],
    "total": [
        "print(sum([4,7,9]))",
        "print(4+7+9)",
        "import math;print(math.fsum([4,7,9]))",
    ],
    "double": [
        "double=lambda x: 2*x\nprint(double(6))",
        "def double(x): return x+x\nprint(double(6))",
        "def double(n): return sum([n,n])\nprint(double(6))",
    ],
    "welcome": [
        "greet=lambda x:f'Hi, {x}'\nprint(greet('Pip'))",
        "def greet(n): return 'Hi, {}'.format(n)\nprint(greet('Pip'))",
        "def greet(n): return ', '.join(['Hi',n])\nprint(greet('Pip'))",
    ],
    "indexfix": [
        "print(['red','blue'][1])",
        "colors=['red','blue'];print(colors.pop())",
        "print(next(reversed(['red','blue'])))",
    ],
    "colon": [
        "if 5 >= 5: print('Go')",
        "n=5;print('Go' if n>=5 else 'Wait')",
        "score=5\nif not score<5:\n print('Go')",
    ],
    "lookup": [
        "print(dict(pen=3,pad=7).get('pen'))",
        "print({'pen':3,'pad':7}.pop('pen'))",
        "for k,v in dict(pen=3,pad=7).items():\n if k=='pen': print(v)",
    ],
    "missing": [
        "stock=lambda d:d.get('pens',0)\nprint(stock({}))",
        "def stock(d): return d['pens'] if 'pens' in d else 0\nprint(stock({}))",
        "def stock(d):\n try: return d['pens']\n except KeyError: return 0\nprint(stock({}))",
    ],
    "readfile": [
        "import io;print(next(io.StringIO('sun\\nmoon')).strip())",
        "import io;print(io.StringIO('sun\\nmoon').read().splitlines()[0])",
        "import io;f=io.StringIO('sun\\nmoon');print(f.readlines()[0],end='')",
    ],
    "writefile": [
        "import io;f=io.StringIO();f.writelines(['sun','set']);print(f.getvalue())",
        "import io;f=io.StringIO();print('sun','set',sep='',file=f);print(f.getvalue())",
        "import io;f=io.StringIO();f.write('sun'+'set');f.seek(0);print(f.read())",
    ],
    "box": [
        "from dataclasses import dataclass\n@dataclass\nclass Box: size:int\nprint(Box(4).size)",
        "from collections import namedtuple\nBox=namedtuple('Box','size')\nprint(Box(4).size)",
        "class Box:\n def __init__(self,v): self.v=v\n @property\n def size(self): return self.v\nprint(Box(4).size)",
    ],
    "square": [
        "class Square:\n def __init__(self,x): self.x=x\n def area(self): return self.x*self.x\nprint(Square(3).area())",
        "from dataclasses import dataclass\n@dataclass\nclass Square:\n side:int\n def area(self): return pow(self.side,2)\nprint(Square(3).area())",
        "class Square:\n def __init__(self,s): self.a=s*s\n def area(self): return self.a\nprint(Square(3).area())",
    ],
    "visits": [
        "print(sum(dict(rows).values()))",
        "print(sum(r[1] for r in rows))",
        "t=0\nfor d,v in rows: t+=v\nprint(t)",
    ],
    "mean": [
        "import statistics;print(statistics.mean(dict(rows).values()))",
        "v=[n for _,n in rows];print(sum(v)//len(v))",
        "print(sum(dict(rows).values())/3)",
    ],
    "peak": [
        "d=dict(rows);print(max(d,key=d.get))",
        "print(sorted(rows,key=lambda t:t[1])[-1][0])",
        "print(max((v,k) for k,v in rows)[1])",
    ],
    "chart": [
        "chart(n for _,n in rows)",
        "chart(dict(rows).values())",
        "days,counts=zip(*rows);chart(counts)",
    ],
}


def outputs(*values):
    return [f"print({v!r})" for v in values]


WRONG = {
    "math": [
        "print(15+27)",
        "print(42,58,56)",
        "print(42,142,56,sep='\\n')",
        "print(42,58,15,sep='\\n')",
    ],
    "stars": [
        "for i in range(5): print('*'*i)",
        "print('*'*5)",
        "for i in range(1,5): print('*'*i)",
        "for i in range(5,0,-1): print('*'*i)",
    ],
    "types": ["print('100'+'50')", "print('100'+50)", "print(100-50)", "int('100')+50"],
    "degrees": [
        "print(77-32*5/9)",
        "print(77*5/9)",
        "print((77-32)*9/5)",
        "print(77-32)",
    ],
    "parity": outputs("Even!", "Odd", 1, True),
    "age": outputs("Child", "Adult", "Teen", 13),
    "grades": [
        "grade=lambda h:90\nprint(grade(5))",
        "grade=lambda h:h*10\nprint(grade(5))",
        "print(90)",
        "def grade(n): print(40+n*10)\nprint(grade(5))",
    ],
    "movies": [
        "genre=lambda x:'Comedy'\nprint('Comedy')",
        "print('Comedy')",
        "genre=lambda t:'Drama'\nprint(genre('A funny spy'))",
        "genre=lambda t:'Comedy' if t=='funny' else 'Drama'\nprint(genre('A funny spy'))",
    ],
    "binary": [
        "print(bin(25))",
        "print(bin(25)[1:])",
        "print(25)",
        "print(bin(25)[:-2])",
    ],
    "storage": [
        "print(1920*1080)",
        "print(1920+1080*3)",
        "print(1920*1080*24)",
        "print(1920*1080*3/1024)",
    ],
    "trim": outputs("ORBIT", "  orbit  ", "Orbit", "orbi"),
    "word": [
        "print('planet')",
        "print(len('planet')-1)",
        "print(len(['planet']))",
        "print('planet'.len())",
    ],
    "first": outputs("draw", "play", ["read"], ["read", "draw", "play"]),
    "append": outputs("read draw", "walk read draw", ["read", "draw", "walk"], None),
    "countdown": [
        "for i in range(3): print(i)",
        "print(3,2,1)",
        "for i in range(3,1,-1): print(i)",
        "for i in range(3,0): print(i)",
    ],
    "total": ["print(len([4,7,9]))", "print(4+7)", "print(9)", "print('4'+'7'+'9')"],
    "double": [
        "print(12)",
        "double=lambda n:12\nprint(double(6))",
        "double=lambda n:n**2\nprint(double(6))",
        "def double(n): print(n*2)\nprint(double(6))",
    ],
    "welcome": [
        "print('Hi, Pip')",
        "greet=lambda n:'Hi, Pip'\nprint(greet('Pip'))",
        "greet=lambda n:'Hi'+n\nprint(greet('Pip'))",
        "greet=lambda n:'Hi, name'\nprint(greet('Pip'))",
    ],
    "indexfix": [
        "print(['red','blue'][2])",
        "print(['red','blue'][0])",
        "print(['red','blue'][-1:])",
        "print('blue'[-1])",
    ],
    "colon": [
        "if 5>=5 print('Go')",
        "if 5>5: print('Go')",
        "if 5>=5:\nprint('Go')",
        "if 5>=5: print(Go)",
    ],
    "lookup": [
        "print(dict(pen=3,pad=7)['pad'])",
        "print('pen')",
        "print(dict(pen=3)[0])",
        "print(dict(pen=3).get('Pen'))",
    ],
    "missing": [
        "stock=lambda d:0\nprint(stock({}))",
        "stock=lambda d:d['pens']\nprint(stock({}))",
        "stock=lambda d:d.get('pens')\nprint(stock({}))",
        "stock=lambda d:d.get('pads',0)\nprint(stock({}))",
    ],
    "readfile": [
        "import io;f=io.StringIO('sun\\nmoon');print(" + s + ")"
        for s in ["f.read()", "f.readlines()", "f.read(2)", "f.readline"]
    ],
    "writefile": [
        "import io;f=io.StringIO();f.write('sun');print(" + s + ")"
        for s in ["f.read()", "f.write('set')", "f.getvalue()", "f.getvalue()+' set'"]
    ],
    "box": [
        "print(4)",
        "class Box: size=4\nprint(4)",
        "class Box:\n def __init__(self,n): self.size=4\nprint(Box(4).size)",
        "class Box:\n def __init__(self,n): size=n\nprint(Box(4).size)",
    ],
    "square": [
        "print(9)",
        "class Square: pass\nprint(9)",
        "class Square:\n def __init__(self,n): self.side=n\n def area(self): return 9\nprint(9)",
        "class Square:\n def area(self): return side*2\nprint(Square(3).area())",
    ],
    "visits": [
        "print(len(rows))",
        "print(sum(rows))",
        "print(max(dict(rows).values()))",
        "print(sum(n for d,n in rows[1:]))",
    ],
    "mean": [
        "print(sum(dict(rows).values()))",
        "print(len(rows))",
        "print(sum(rows)/3)",
        "print(sum(dict(rows).values())/2)",
    ],
    "peak": [
        "print(max(rows)[0])",
        "print(max(dict(rows).values()))",
        "print(rows[0][0])",
        "print(max(rows,key=lambda x:x[1]))",
    ],
    "chart": ["chart(rows)", "chart([4,6,8])", "print([4,8,6])", "chart([4,8])"],
}
