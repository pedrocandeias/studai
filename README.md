# StudAI

Um assistente de estudo de bolso. Carrega-se no botão, faz-se uma pergunta em voz alta e o StudAI responde por voz, em português. Não tem ecrã: serve para tirar uma dúvida sem pegar no telemóvel.

![StudAI](docs/renders/hero.jpg)

O projeto inclui tudo o que é preciso para construir um: programa, placa de circuito, lista de componentes e peças para impressão 3D.

## Design

A caixa inspira-se no **Braun T3**, o rádio de bolso que Dieter Rams desenhou em 1958. O T3 resume-se a uma grelha de furos e a um disco numa caixa lisa. O StudAI parte da mesma ideia:

- a **grelha** deixa passar o som e a luz do LED;
- o **disco** é o único comando: carregar para falar;
- a **ranhura** aberta no eixo da grelha fica sobre a câmara do módulo;
- a caixa é um só volume com cantos de 1,5 mm de raio, e pode andar ao pescoço.

O amarelo substitui o branco do original. O StudAI é um projeto independente, sem ligação à Braun.

| | |
|---|---|
| ![De frente](docs/fotos/frente.jpg) | ![LED aceso](docs/fotos/led-aceso.jpg) |
| ![Protótipos](docs/fotos/prototipos.jpg) | ![Circuito montado em placa perfurada](docs/fotos/circuito-montado.jpg) |

![StudAI encostado ao ouvido](docs/fotos/em-uso/em-uso-2.jpg)

Mais fotos em [`docs/fotos/em-uso/`](docs/fotos/em-uso).

## Como funciona

1. O botão inicia uma gravação de 5 segundos, guardada em WAV no cartão SD.
2. O Deepgram transcreve o áudio.
3. A OpenAI (`gpt-3.5-turbo`) gera a resposta.
4. O Google TTS lê a resposta no altifalante.

O LED acende durante a gravação e a resposta, e pisca durante o processamento ou em caso de erro. É preciso WiFi. O áudio e as perguntas são enviados para estes serviços. A câmara não é usada pelo programa atual.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `firmware/studai/` | Programa principal |
| `firmware/testes/` | Testes isolados do botão, microfone e altifalante |
| `pcb/` | Projeto KiCad, [lista de componentes](pcb/BOM.csv) e [Gerbers](pcb/fabrico/studai-gerbers.zip) |
| `modelos-3d/stl/` | Peças para imprimir |
| `modelos-3d/cad/` | Modelo FreeCAD paramétrico e STEP |
| `docs/` | Circuito, desenhos técnicos, renders e fotos |
| `index.html` | Página do projeto, para o GitHub Pages |

## Circuito

![Diagrama de ligações](docs/circuito/ligacoes.png)

| Componente | Pino |
|---|---|
| MAX98357A BCLK | D4 |
| MAX98357A LRC | D5 |
| MAX98357A DIN | D7 |
| Botão (liga a GND, pull-up interno) | D0 |
| LED branco, com resistência de 47 Ω | D3 |
| Microfone PDM (integrado) | GPIO 42 (CLK), 41 (DATA) |
| Cartão SD (integrado) | GPIO 21 (CS); ocupa também D8, D9 e D10 |

Esquema completo: [PDF](docs/circuito/esquema.pdf) ou [imagem](docs/circuito/esquema.png). O teste do botão usa o LED em D1, e não em D3.

## Placa

![Placa de circuito](docs/renders/pcb.jpg)

A placa mede 61 × 45,5 mm, tem 2 camadas e só usa componentes de furo. Recebe os dois módulos e assenta no rebordo do suporte impresso. **Ainda não foi fabricada nem testada**: passa as verificações do KiCad, mas o protótipo das fotos usa placa perfurada. Antes de encomendar, compara os teus módulos com uma impressão da placa à escala 1:1.

Na montagem:

- solda o XIAO com os pinos encostados à placa, sem suporte fêmea, para a ficha USB alinhar com a abertura;
- corta rente os terminais por baixo: há 3,5 mm até ao fundo do suporte;
- alimenta por USB. O amplificador liga aos 5 V do USB, por isso não trabalha só com uma bateria ligada ao XIAO.

## Programa

1. No Arduino IDE, instala o suporte para placas ESP32 (3.x, necessário para `ESP_I2S.h`).
2. Instala as bibliotecas ArduinoJson e [ESP32-audioI2S](https://github.com/schreibfaul1/ESP32-audioI2S).
3. Em `firmware/studai/`, copia `secrets.example.h` para `secrets.h` e preenche o WiFi e as chaves Deepgram e OpenAI.
4. Abre `firmware/studai/studai.ino`, escolhe a placa XIAO_ESP32S3 e carrega.

O teste do altifalante tem o seu próprio `secrets.h`, só com o WiFi.

## Impressão 3D

![Vista explodida](docs/renders/explodida.jpg)

![As quatro peças impressas](docs/renders/pecas.jpg)

| Peça | Dimensões (mm) |
|---|---|
| `caixa.stl` | 70,8 × 53 × 33,5 |
| `suporte-pcb.stl` | 64,5 × 49 × 16,5 |
| `botao.stl` | 16,6 × 19,1 × 13 |
| `tampa-usb.stl` | 5,5 × 17,7 × 10 |

Para alterar as peças, abre `modelos-3d/cad/studai.FCStd` no FreeCAD: as medidas principais estão na folha `Parametros`. O modelo foi recriado a partir dos STL e pode ser regenerado com `gerar_modelo.py`. `prototipo-inicial.f3d` é um estudo anterior em Fusion 360, com outra forma.

As cotas estão no [desenho técnico](docs/desenhos/desenho-tecnico.pdf). O desenho mostra o botão com 15 mm de altura; o STL é uma versão posterior, com 13 mm.

## Autor e licença

Criado por **Pedro Candeias**. Licença [Creative Commons Atribuição 4.0 Internacional](LICENSE) (CC BY 4.0): podes usar, alterar e partilhar, também para fins comerciais, desde que indiques o autor.
