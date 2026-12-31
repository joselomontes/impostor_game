import re
import subprocess
import threading
import time
import urllib.request
from juego import Handler, ThreadingHTTPServer


def start():
    with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        origin = f'http://127.0.0.1:{server.server_port}'
        print('Abriendo el juego en Internet. Presiona Control+C para cerrar la liga.')
        command = ['/opt/homebrew/bin/cloudflared', 'tunnel', '--url', origin]
        with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) as tunnel:
            try:
                opened = False
                for line in tunnel.stdout:
                    match = re.search(r'https://[a-z0-9-]+\.trycloudflare\.com\b', line)
                    if not match or opened:
                        if 'ERR' in line:
                            print(line.strip())
                        continue
                    url = match.group()
                    print('Crea tu sala en', url + '/#crear')
                    print('Comparte la liga que aparece dentro de la sala. Deja esta ventana abierta.')
                    for _ in range(15):
                        try:
                            with urllib.request.urlopen(url, timeout=3) as response:
                                if b'El impostor' in response.read():
                                    subprocess.run(['open', url + '/#crear'], check=True)
                                    opened = True
                                    print('Juego disponible.')
                                    break
                        except OSError:
                            pass
                        time.sleep(1)
                    if not opened:
                        print('Abriendo la sala desde la Mac. Comprueba la liga desde el celular.')
                        subprocess.run(['open', origin + '/#crear=' + url.split('//')[1]], check=True)
                        opened = True
            finally:
                tunnel.terminate()
                try:
                    tunnel.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    tunnel.kill()


if __name__ == '__main__':
    try:
        start()
    except KeyboardInterrupt:
        print('Liga cerrada.')
