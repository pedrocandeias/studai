# StudAI

Um assistente de estudo de bolso. Carrega-se no botão, faz-se uma pergunta em voz alta e o StudAI responde em português, **por condução óssea**. Não tem ecrã nem altifalante: um motor faz vibrar o osso occipital, na parte de trás da cabeça, e a resposta chega ao ouvido interno pelo osso.

![StudAI](docs/renders/hero.jpg)

Página do projeto: [português](https://pedrocandeias.github.io/studai/) e [inglês](https://pedrocandeias.github.io/studai/en.html)

Foi pensado para estudantes do ensino superior: permite tirar uma dúvida na aula, na biblioteca ou num café sem pegar no telemóvel e sem incomodar quem está ao lado. Como não tapa os ouvidos, continua-se a ouvir o que se passa à volta.

O nome vem de *Supportive Technology for User-Driven Development and AI Interaction*. O projeto nasceu no Mestrado em Design e Desenvolvimento de Produto do IPCA, em janeiro de 2025.

O projeto inclui tudo o que é preciso para construir um: programa, placa de circuito, lista de componentes e peças para impressão 3D.

## Design

A caixa inspira-se no **Braun T3**, o rádio de bolso que Dieter Rams desenhou em 1958. O T3 resume-se a uma grelha de furos e a um disco numa caixa lisa. O StudAI parte da mesma ideia:

- a **grelha** deixa entrar a voz e sair a luz do LED;
- o **disco** é o único comando: carregar para falar;
- a **ranhura** aberta no eixo da grelha fica sobre a câmara do módulo;
- a caixa é um só volume com cantos de 1,5 mm de raio, e pode andar ao pescoço.

O amarelo substitui o branco do original. O StudAI é um projeto independente, sem ligação à Braun.

| | |
|---|---|
| ![De frente](docs/fotos/frente.jpg) | ![LED aceso](docs/fotos/led-aceso.jpg) |
| ![Protótipos](docs/fotos/prototipos.jpg) | ![Circuito montado em placa perfurada](docs/fotos/circuito-montado.jpg) |

![StudAI encostado à cabeça](docs/fotos/em-uso/em-uso-2.jpg)

Mais fotos em [`docs/fotos/em-uso/`](docs/fotos/em-uso).

## Processo e resultados

O StudAI seguiu uma metodologia de design centrado no utilizador: inquéritos e entrevistas a estudantes, definição de requisitos, protótipos sucessivos e testes.

Dos inquéritos saíram os requisitos principais: pesquisar depressa sem perder a atenção, ser discreto e leve, e proteger a privacidade.

O protótipo foi avaliado com a *System Usability Scale* (SUS) e entrevistas breves. A média ficou acima de 70 em 100, o limiar habitual de "aceitável". A amostra era pequena, por isso o resultado é apenas indicativo. As entrevistas apontaram duas melhorias:

- **tamanho**: algumas pessoas acharam o objeto grande demais para agarrar bem;
- **lado de escuta**: não é evidente que se encosta à cabeça o lado oposto aos furos. Falta um sinal que o indique.

O processo completo está no [relatório final](docs/relatorio/relatorio_final_studai_v10.pdf) (PDF, 30 páginas, janeiro de 2025). Duas correções ao relatório:

- o amplificador usado é o **MAX98357A**, e não o MAX98306 (página 17);
- o motor encosta ao **osso occipital**, e não ao mastoide (página 16).

## Como funciona

1. O botão inicia uma gravação de 5 segundos, guardada em WAV no cartão SD.
2. O Deepgram transcreve o áudio.
3. A OpenAI (`gpt-3.5-turbo`) gera a resposta.
4. O Google TTS transforma a resposta em som.
5. O amplificador envia esse som para o motor de condução óssea. Para ouvir, encosta-se a base do StudAI ao osso occipital.

O LED acende durante a gravação e a resposta, e pisca durante o processamento ou em caso de erro. É preciso WiFi. O áudio e as perguntas são enviados para estes serviços. A câmara não é usada pelo programa atual.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `firmware/studai/` | Programa principal |
| `firmware/testes/` | Testes isolados do botão, microfone e motor de condução óssea (`altifalante/`) |
| `pcb/` | Projeto KiCad, [lista de componentes](pcb/BOM.csv) e [Gerbers](pcb/fabrico/studai-gerbers.zip) |
| `modelos-3d/stl/` | Peças para imprimir |
| `modelos-3d/cad/` | Modelo FreeCAD paramétrico e STEP |
| `docs/` | Relatório, circuito, desenhos técnicos, renders e fotos |
| `index.html`, `en.html` | Página do projeto em português e inglês, para o GitHub Pages |
| `pagina/` | Modelo e textos da página. Depois de os alterar, corre `python3 pagina/gerar.py` |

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
| Motor de condução óssea, 8 Ω e 1 W | Saída do MAX98357A |
| Bateria LiPo de 3,7 V e 250 mAh (20 × 30 × 5 mm) | Contactos BAT, na face de baixo do XIAO |

O XIAO carrega a bateria pela ficha USB-C. Com bateria, o pino 5V do módulo não tem tensão. Por isso, o amplificador recebe energia por dois díodos Schottky 1N5817: um do USB, outro da bateria.

Esquema completo: [PDF](docs/circuito/esquema.pdf) ou [imagem](docs/circuito/esquema.png). O teste do botão usa o LED em D1, e não em D3.

## Placa

![Placa de circuito](docs/renders/pcb.jpg)

A placa mede 61 × 45,5 mm, tem 2 camadas e só usa componentes de furo. Recebe os dois módulos e assenta no rebordo do suporte impresso. **Ainda não foi fabricada nem testada**: passa as verificações do KiCad, mas o protótipo das fotos usa placa perfurada. Antes de encomendar, compara os teus módulos com uma impressão da placa à escala 1:1.

Na montagem:

- solda o XIAO com os pinos encostados à placa, sem suporte fêmea, para a ficha USB alinhar com a abertura;
- corta rente os terminais por baixo: há 3,5 mm até ao fundo do suporte;
- antes de soldar o XIAO, solda dois fios curtos aos contactos BAT+ e BAT−, na face de baixo, e passa-os pelos furos com o mesmo nome na placa;
- **confirma a polaridade da ficha da bateria** com um multímetro: o `+` está marcado na placa e a ordem dos fios varia entre fabricantes. Trocada, estraga o módulo;
- o motor cabe entre os apoios do fundo do suporte (14,6 mm de largura, 8 mm de altura livre) e a bateria no espaço ao lado. Os cabos sobem pela abertura da placa.

Não há interruptor: para desligar por completo, retira a ficha da bateria. O carregamento é lento: a Seeed indica 50 mA para o XIAO ESP32S3 base, o que dá mais de 5 horas para 250 mAh.

## Programa

1. No Arduino IDE, instala o suporte para placas ESP32 (3.x, necessário para `ESP_I2S.h`).
2. Instala as bibliotecas ArduinoJson e [ESP32-audioI2S](https://github.com/schreibfaul1/ESP32-audioI2S).
3. Em `firmware/studai/`, copia `secrets.example.h` para `secrets.h` e preenche o WiFi e as chaves Deepgram e OpenAI.
4. Abre `firmware/studai/studai.ino`, escolhe a placa XIAO_ESP32S3 e carrega.

O teste `altifalante` serve para o motor de condução óssea e tem o seu próprio `secrets.h`, só com o WiFi.

## Impressão 3D

![Vista explodida](docs/renders/explodida.jpg)

![As quatro peças impressas](docs/renders/pecas.jpg)

| Peça | Dimensões (mm) |
|---|---|
| `caixa.stl` | 70,8 × 53 × 33,5 |
| `suporte-pcb.stl` | 64,5 × 49 × 16,5 |
| `botao.stl` | 16,6 × 19,1 × 13 |
| `tampa-usb.stl` | 5,5 × 17,7 × 10 |

O protótipo foi impresso em PLA Prusament, em Pineapple Yellow e Prusa Orange. As peças encaixam por cliques, sem parafusos.

Para alterar as peças, abre `modelos-3d/cad/studai.FCStd` no FreeCAD: as medidas principais estão na folha `Parametros`. O modelo foi recriado a partir dos STL e pode ser regenerado com `gerar_modelo.py`. `prototipo-inicial.f3d` é um estudo anterior em Fusion 360, com outra forma.

As cotas estão no [desenho técnico](docs/desenhos/desenho-tecnico.pdf). O desenho mostra o botão com 15 mm de altura; o STL é uma versão posterior, com 13 mm.

## Autor e licença

Criado por **Pedro Candeias**. Licença [Creative Commons Atribuição 4.0 Internacional](LICENSE) (CC BY 4.0): podes usar, alterar e partilhar, também para fins comerciais, desde que indiques o autor.

A licença não abrange as imagens de terceiros incluídas no relatório (fotografias de outros produtos e pessoas, o rádio Braun T3 e o diagrama do Design Council) nem o logótipo do IPCA, que pertencem aos respetivos titulares.
