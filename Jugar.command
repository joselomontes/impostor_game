#!/bin/zsh
cd -- "${0:A:h}" || exit 1
if curl -fsS --max-time 2 http://localhost:8765/ | grep -q 'De incógnito'; then
  open 'http://localhost:8765/#jugar'
  exit 0
fi
(sleep 1 && open 'http://localhost:8765/#jugar') &
echo "Deja esta ventana abierta mientras juegan."
exec /usr/bin/python3 juego.py
