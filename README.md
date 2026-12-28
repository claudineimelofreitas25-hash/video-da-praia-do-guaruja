# video-da-praia-do-guaruja

Vídeo de drone (Mavic 3) da praia de Pitangueiras, no Guarujá, em 28/12/2026. 1min36, 16:9, para o YouTube.

## Arquivos

- `final/guaruja_youtube_16x9.mp4`: vídeo pronto, recomprimido para caber no limite de 100 MB por arquivo do GitHub
- `final/capa_youtube.jpg`: capa (1280x720)
- `audio/narracao.mp3`: narração (voz de IA)
- `audio/trilha_original.mp3`: música criada do zero por `scripts/music.py`
- `scripts/`: código da montagem

## Título

SEGUNDA-FEIRA e o GUARUJÁ já está ASSIM! 😱 Praia LOTADA vista de drone

## Descrição

Segunda-feira, 28 de dezembro de 2026, e a praia de Pitangueiras, no Guarujá, já está lotada! Imagens de drone (Mavic 3) mostrando a praia, a Ilha da Pompeba, o mar de prédios, o morro e Santos lá no fundo. Você encarava? Comenta aí! 👇

#guaruja #pitangueiras #litoralsp #drone #praia

## Refazer o vídeo

O vídeo bruto do drone não está aqui. Precisa de `ffmpeg`, Python 3 e da fonte Inter instalada (caminho no começo de `scripts/render.py`).

```
pip install -r requirements.txt
scripts/montar.sh caminho/do/video_do_drone.mp4
```

Os tempos das cenas e a posição do barquinho foram marcados para o arquivo de 640x360 e 8min31. Com outro arquivo, mesmo o original em 4K, é preciso ajustar `scripts/track.py` e `scripts/render.py`.
