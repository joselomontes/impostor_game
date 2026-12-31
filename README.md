# El impostor

Juego de deducción para **3 a 20 personas**. Todos menos el impostor reciben la misma palabra. Por turnos, den una pista sin revelar la palabra y después voten por quien crean que está improvisando.

**¿Te invitaron?** Abre la liga de la sala en el navegador de tu celular, escribe un nombre distinto al de los demás y entra. Solo quien organiza necesita una computadora. Si juegan a distancia, usen una llamada para escuchar las pistas.

## Cada quien en su celular, incluso con datos móviles

Una persona levanta el juego con Docker y abre un túnel temporal con Cloudflare. Los demás pueden entrar desde cualquier red.

1. Instala y abre [Docker Desktop](https://www.docker.com/products/docker-desktop/) o usa Docker Engine con Compose.
2. En GitHub selecciona **Code → Download ZIP**, descomprime el archivo y abre una terminal en la carpeta que contiene `compose.yaml`. Si tienes Git, también puedes descargarlo así:

   ```sh
   git clone https://github.com/joselomontes/impostor_game.git
   cd impostor_game
   ```

3. Ejecuta este comando y deja la terminal abierta durante la partida.

   ```sh
   docker compose --profile internet up --build
   ```

4. Busca en las líneas de `nube` una dirección parecida a `https://ejemplo.trycloudflare.com`. Abre **la dirección HTTPS que salió en tu terminal** en tu celular. Puedes agregar `/#crear` al final para ir directo a crear la sala.
5. Crea la sala con tu nombre. Toca **Copiar liga** y envíala al grupo. La invitación incluye `?sala=` y el código. Evita compartir la dirección de localhost o la IP interna de Docker.
6. Espera a que aparezcan todos los nombres antes de iniciar. Cada persona consulta su tarjeta en privado y vota desde su celular.

Mantén la computadora encendida, conectada y sin suspender. Para terminar, presiona **Ctrl+C** en la terminal y ejecuta `docker compose --profile internet down`.

La liga es pública y temporal. Compártela solo con tu grupo. Al volver a abrir el túnel, usa la nueva dirección. Las salas se guardan en memoria y se pierden al reiniciar el servidor. El juego está pensado para partidas casuales.

## Otras formas de jugar

### Un solo dispositivo con Docker

Ejecuta `docker compose up --build` y abre [el modo local](http://localhost:8765/#jugar) en esa computadora. Escribe los nombres y pasen el dispositivo por turnos. Este comando solo publica el juego en la propia computadora.

### Misma red Wi-Fi sin Docker

Con Python 3.9 o superior, ejecuta `python3 juego.py` (en Windows, `py juego.py`). Abre [crear sala](http://localhost:8765/#crear) en la computadora y comparte la liga que aparece en la sala. Si prefieres usar un solo celular, abre `http://IP-DE-LA-COMPUTADORA:8765/#jugar` en ese celular, sustituyendo la IP por la dirección local de la computadora.

En Mac también puedes abrir `Jugar.command` para jugar pasando la computadora.

### Internet desde Mac sin Docker

Si tienes Python 3 en `/usr/bin/python3` y Homebrew en `/opt/homebrew`, instala el túnel con `brew install cloudflared`. Abre `Jugar con Cloudflare.command` o ejecuta `python3 -u nube.py`. Sigue las instrucciones de la terminal, crea la sala y comparte la liga. Presiona **Ctrl+C** para cerrar el túnel.

## Si algo falla

- **La liga tarda en abrir.** Espera unos segundos y recarga. Verifica que el túnel siga activo y que estés usando la dirección de esta sesión.
- **El puerto 8765 está ocupado.** Cierra la instancia anterior del juego antes de iniciar otra.
- **El celular no entra por Wi-Fi.** Comprueba que ambos estén en la misma red y que la liga tenga la IP de la computadora. Algunas redes de invitados aíslan los dispositivos. En ese caso usa la opción con Cloudflare.
- **El botón de copiar no funciona.** Selecciona la liga de la sala y cópiala manualmente.
