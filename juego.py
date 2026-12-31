import json, secrets, socket, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

words = {
    'Comida': 'Tacos al pastor|Pozole|Chilaquiles|Sushi|Pizza|Guacamole|Elote|Tamales|Helado|Hamburguesa|Enchiladas|Pan de muerto',
    'Lugares': 'Aeropuerto|Cine|Playa|Escuela|Hospital|Gimnasio|Biblioteca|Estadio|Museo|Zoológico|Mercado|Parque de diversiones',
    'Animales': 'Ajolote|Tiburón|Pingüino|Jirafa|Cocodrilo|Pulpo|Gato|Panda|Delfín|Murciélago|Camaleón|Capibara',
    'Objetos': 'Paraguas|Celular|Espejo|Mochila|Bicicleta|Guitarra|Almohada|Licuadora|Reloj|Control remoto|Audífonos|Cepillo de dientes'
}
rooms = {}
lock = threading.Lock()
try:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.connect(('192.0.2.1', 80))
        address = s.getsockname()[0]
except OSError:
    address = socket.gethostname()

def check(ok, msg='La partida cambió. Intenta de nuevo.'):
    if not ok:
        raise ValueError(msg)

def play(d):
    a = d['action']
    code = d.get('code','')
    token = d.get('token','')
    now = time.monotonic()
    for k in list(rooms):
        if now-rooms[k]['time'] > 21600:
            del rooms[k]
    if a in ('create','join'):
        names = [n.strip() for n in d['names']]
        check(1 <= len(names) <= 20 and all(0<len(n)<=24 for n in names), 'Usa nombres de 1 a 24 caracteres. Máximo 20 jugadores.')
        check(len(set(n.casefold() for n in names))==len(names),'Usen nombres distintos.')
        token = secrets.token_urlsafe()
        if a=='create':
            while True:
                code=''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(5))
                if code not in rooms:
                    break
            local = bool(d.get('local'))
            check(len(names)>=3 if local else len(names)==1,'Se necesitan al menos tres jugadores.')
            rooms[code]=dict(names=names, keys=[token], local=local, phase='lobby', round=0, time=now)
        else:
            check(code in rooms,'No encontré esa sala.')
            r=rooms[code]
            check(not r['local'] and r['phase']=='lobby' and len(r['names'])<20 and len(names)==1,'La sala ya está jugando o está llena.')
            check(names[0].casefold() not in map(str.casefold,r['names']),'Ese nombre ya está ocupado.')
            r['names'].extend(names)
            r['keys'].append(token)
    check(code in rooms and token in rooms[code]['keys'],'Sesión vencida.')
    r=rooms[code]
    r['time']=now
    i=r['keys'].index(token)
    n=len(r['names'])
    local=r['local']
    phase=r['phase']
    if a in ('start','next','end','vote','reset','remove'):
        check(d['round']==r['round'] and d['phase']==phase)
        check(i==0 or a=='vote')
        if a=='start':
            check(phase in ('lobby','result') and n>=3)
            cat=d['category'] or secrets.choice(list(words))
            choices=words[cat].split('|')
            r.update(category=cat,word=secrets.choice([w for w in choices if w!=r.get('word')]),
                     spy=secrets.randbelow(n),first=secrets.randbelow(n),turn=0,votes={},phase='cards' if local else 'talk',round=r['round']+1)
        elif a=='next':
            check(phase=='cards' and d['turn']==r['turn'])
            r['turn']+=1
            if r['turn']==n:
                r['phase']='talk'
        elif a=='vote':
            check(phase=='talk' and not local and i not in r['votes'] and d['target'] in range(n) and i!=d['target'])
            r['votes'][i]=d['target']
            if len(r['votes'])==n:
                r['phase']='result'
        elif a=='end':
            check(phase=='talk')
            r['phase']='result'
        elif a=='remove':
            check(phase=='lobby' and not local and 0<d['target']<n and r['names'][d['target']]==d['name'])
            for field in ('names','keys'):
                r[field].pop(d['target'])
        else:
            check(phase=='result')
            r['phase']='lobby'
    out={k:r[k] for k in ('local','names','round','phase')}
    out.update(code=code,token=token,me=i,url=f'http://{address}:8765/?sala={code}',categories=list(words))
    if r['phase']!='lobby':
        out.update(category=r['category'],first=r['first'],turn=r['turn'],count=len(r['votes']),voted=i in r['votes'])
        if r['phase']=='result':
            out.update(word=r['word'],spy=r['spy'],scores=[list(r['votes'].values()).count(j) for j in range(n)])
        elif not local or r['phase']=='cards':
            out['secret']=None if (r['turn'] if local else i)==r['spy'] else r['word']
    return out

class Handler(BaseHTTPRequestHandler):
    def reply(self,data,mime):
        self.send_response(200)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        self.reply(Path(__file__).with_name('index.html').read_bytes(),'text/html')
    def do_POST(self):
        try:
            check(self.headers.get('Content-Type')=='application/json')
            data=json.loads(self.rfile.read(min(8192,int(self.headers['Content-Length']))))
            with lock:
                body=json.dumps(play(data)).encode()
        except ValueError as e:
            body=json.dumps(dict(error=str(e))).encode()
        except (TypeError,KeyError,AttributeError):
            body=b'{"error":"Solicitud incorrecta"}'
        self.reply(body,'application/json')
    def log_message(self,*args):
        pass

if __name__=='__main__':
    print('http://localhost:8765',address,flush=True)
    ThreadingHTTPServer(('',8765),Handler).serve_forever()
