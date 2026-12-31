import subprocess, tempfile, threading
from juego import play, Handler, ThreadingHTTPServer, Path

class TestHandler(Handler):
    def do_GET(self):
        html = Path(__file__).with_name('index.html').read_text()
        script = """
        <script>
        window.onerror = msg => document.title = msg
        document.querySelector('details').open=true
        document.querySelector('details button').click()
        document.getElementById('names').value = 'Ana'
        document.querySelector('#app button').click()
        setTimeout(() => document.title = document.querySelector('#app h1')?.textContent?.length === 5 && app.textContent.includes('Ana') ? 'SALA OK' : app.textContent, 1000)
        </script>
        """
        if self.path.startswith('/?sala='):
            script = """
            <script>
            document.getElementById('names').value='Luis'
            document.querySelector('#app button').click()
            setTimeout(()=>{if(app.textContent.includes('Ana') && app.textContent.includes('Luis') && $('roomLink').value.endsWith('?sala='+invite))document.title='INVITACIÓN OK'},1000)
            </script>
            """
        if self.path=='/local':
            script = """
            <script>
            const clickFirst = () => document.querySelector('#app button').click()
            clickFirst()
            $('names').value='Ana, Luis, Fer'
            const draw=render
            let seen=[]
            render=()=>{
                draw()
                if(card.open || card.textContent)throw Error('Rol visible')
                setTimeout(()=>{
                    if(s.phase==='cards'){
                        clickFirst()
                        if((getComputedStyle(card.querySelector('h2')).color==='rgb(149, 0, 24)') !== (s.secret===null))throw Error('Color de rol incorrecto')
                        seen.push(card.querySelector('h2').textContent)
                        setTimeout(()=>card.querySelector('button').click(),500)
                    }else if(s.phase==='result'){
                        if(getComputedStyle(app.querySelector('h2')).color==='rgb(149, 0, 24)' && seen.length===3 && seen[s.spy]==='Eres el impostor' && seen.filter(x=>x===s.word).length===2)
                            document.title='LOCAL OK'
                    }else clickFirst()
                },50)
            }
            clickFirst()
            </script>
            """
        self.reply((html+script).encode(),'text/html')

with ThreadingHTTPServer(('127.0.0.1',0),TestHandler) as server, tempfile.TemporaryDirectory() as profile:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    code=play(dict(action='create',names=['Ana']))['code']
    for route, expected in [('/', 'SALA OK'),('/local','LOCAL OK'),('/?sala='+code,'INVITACIÓN OK')]:
        dom=subprocess.check_output(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless','--no-first-run','--user-data-dir='+profile,'--virtual-time-budget=5000','--dump-dom',f'http://127.0.0.1:{server.server_port}{route}'],stderr=subprocess.DEVNULL,text=True,timeout=20)
        title=dom.split('<title>')[1].split('</title>')[0]
        print(title)
        assert title==expected
