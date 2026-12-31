FROM python:3.13-slim
WORKDIR /app
COPY juego.py index.html ./
USER 10001
EXPOSE 8765
CMD ["python", "-B", "juego.py"]
