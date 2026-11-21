# Quiz do totem GeoVision

Funciona 100% offline: basta abrir `index.html` no Chrome/Edge. Para o totem, use tela cheia:

```
chrome.exe --kiosk --app=file:///C:/caminho/quiz-totem/index.html
```

O palco é 1080x1920 e se ajusta sozinho a qualquer tela vertical.

## Ajustes (topo de `app.js`, objeto `CONFIG`)
- `pesos`: chance-base de cada brinde (garrafa 20, chaveiro 76).
- `multDificuldade` e `multAcerto`: quem escolhe "Difícil" e acerta mais ganha uma leve vantagem em garrafa.
- `estoque`: quantidade de cada brinde (`null` = ilimitado). Quando acaba, sai do sorteio.
- `ociosoSegundos`: volta ao início se ninguém tocar na tela.

## Painel do operador
Toque 5x no canto superior esquerdo: mostra quantos brindes saíram e permite zerar a contagem.

## Perguntas
Edite `perguntas.js` (12 por nível, 4 sorteadas por rodada, sem repetir até acabar o baralho). Mantenha as 4 alternativas com tamanho parecido.
