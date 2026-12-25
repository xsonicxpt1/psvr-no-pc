# PSVR no PC

App de PC (Windows) para jogar os jogos VR do PC com um PlayStation VR.
Inclui guias passo a passo para o **PSVR original** e para o **PSVR2**, verificação do PC e respostas a problemas comuns.

## Como usar

1. Instala o [Python 3](https://www.python.org/downloads/) (marca «Add python.exe to PATH»).
2. Faz duplo clique em `iniciar.bat`.
3. A app abre numa janela própria. Fecha a janela preta para parar a app.

Também podes criar um executável `PSVR no PC.exe` (sem precisar de Python): faz duplo clique em `criar_exe.bat`.
O executável fica na pasta `dist`.

Para instalar sem Python, descarrega o instalador `PSVR-no-PC-Setup.exe` na página de [Releases](https://github.com/xsonicxpt1/psvr-no-pc/releases).

## O que a app faz

- **Guia PSVR (PS4)** (original, com caixa de processamento): 11 passos com o iVRy ou o Trinus PSVR — confirmar o modelo, ligar a caixa (HDMI «HDMI PS4», USB, visor), primeira execução e calibração, ecrã do PSVR (1920×1080) e som pelos fones do visor (USB), SteamVR «Só de pé» (com botão para abrir a configuração da área do SteamVR), comando, controladores com rastreio (Driver4VR com controladores Move e câmara PlayStation, ou controladores de PC VR), uma lista curta de jogos/demos gratuitos (Senza Peso, Allumette, INVASION!, VRChat, War Thunder, Colosse, Buzz Aldrin, Poly Runner VR, VR Flush, DeoVR) com botões para as páginas da Steam e um passo final com dicas para melhorar o desempenho. A checklist fica guardada e o progresso aparece também na barra lateral.
- **Atualizar app**: na barra lateral, o botão «Atualizar app» consulta a última versão no GitHub. Se houver uma nova, descarrega o instalador, confirma-o e instala-o sozinho: a app fecha e volta a abrir já atualizada. A instalação automática só funciona no Windows.
- **Guia PSVR2**: passos com o adaptador oficial da Sony, SteamVR e a app PlayStation VR2.
- **Verificar PC**: testa Windows, RAM, placa gráfica, ecrãs ligados (modo «Estender» ou «Duplicar», resolução e se o PSVR aparece como ecrã), saída de som (inclui a saída predefinida do Windows), Bluetooth, Steam, SteamVR, iVRy (Premium/Lite)/Trinus, app PSVR2 e dispositivos PlayStation VR e da Sony ligados por USB. Os testes ao Windows correm em paralelo, para a verificação ser mais rápida. No fim, a secção «Próximos passos» sugere botões para o que falta (obter o Steam, instalar o SteamVR, iVRy ou Trinus, abrir as definições de ecrã).
- **Copiar relatório**: na vista «Verificar PC», o botão «Copiar relatório» copia o resultado da última verificação para a área de transferência, pronto a colar quando pedires ajuda. O relatório é texto simples e inclui:
  - o título e a data/hora da verificação;
  - a plataforma e o resumo (quantos OK, avisos, falhas e informações);
  - cada grupo de verificações (Sistema, Steam e apps, Dispositivos) com o título, o estado, o valor e a dica de cada item.
  O botão só fica ativo depois de fazeres uma verificação.
- **Reportar problema**: na vista «Verificar PC», o botão «Reportar problema» abre uma issue nova no GitHub, no navegador, com o relatório da verificação já escrito. Podes rever e editar o texto antes de clicares em «Submit new issue». A issue é pública e o relatório inclui dados do PC (sistema, placa gráfica, dispositivos); revê-o antes de enviar. Precisa de uma conta GitHub. O botão só fica ativo depois de fazeres uma verificação.
- **Log do SteamVR**: na vista «Problemas», o botão «Ler log do SteamVR» lê o ficheiro `vrserver.txt` do SteamVR (o último log de arranque) e mostra a causa provável e a solução. A app reconhece problemas com a licença do iVRy, drivers que não carregaram, o visor que não foi encontrado, o USB da caixa, o ecrã/HDMI do PSVR, a placa gráfica, a câmara PlayStation ou os controladores Move e a configuração do SteamVR. Cada resultado mostra também a linha do log que o originou. Só funciona no Windows.
- **Problemas**: soluções para os erros mais comuns, incluindo como atualizar a app, o aviso do Windows SmartScreen ao abrir o instalador, onde está o log de arranque e o que enviar quando a app não abre. A entrada «A app não abre» tem o botão «Abrir pasta do log», que abre `%APPDATA%\psvr-no-pc` no Explorador do Windows. Há também respostas para o som nos fones do PSVR, o visor que não aparece como ecrã no Windows, o SteamVR que não encontra o headset e a imagem a rodar.
- Botões que abrem o Steam, o SteamVR, as páginas oficiais, as definições de ecrã/som/Bluetooth do Windows e a pasta do log. O botão «Reiniciar SteamVR» fecha os processos do SteamVR e abre-o de novo. O botão «Configuração da área» abre a janela de configuração da área do SteamVR.

## Se a app não arrancar (registo de erros)

O executável criado com `criar_exe.bat` não tem janela de consola. Se falhar ao arrancar, os detalhes ficam no ficheiro:

`%APPDATA%\psvr-no-pc\arranque.log`

(Por exemplo: `C:\Users\O_teu_nome\AppData\Roaming\psvr-no-pc\arranque.log`.) No Windows aparece também uma caixa de mensagem com esse caminho. Na vista «Problemas», o botão «Abrir pasta do log» abre essa pasta no Explorador do Windows.

O log guarda, com data e hora, cada arranque, os erros não apanhados, as falhas ao tratar pedidos e as falhas na verificação do PC. Quando passa de 512 KB, o ficheiro anterior fica guardado como `arranque.anterior.log`. A app também escreve este log quando é iniciada com `iniciar.bat` ou com `python psvr_pc.py`.

## Factos importantes

- O **PSVR original (PS4)** não tem suporte oficial da Sony no PC. Precisa da caixa de processamento e de software de terceiros, como o iVRy (pago, na Steam) ou o Trinus PSVR. O visor aparece no Windows como um ecrã 1920×1080 (por vezes «SIE HMD») e dá imagem e orientação (3DoF: roda com a cabeça, mas não segue passos). Os fones do visor recebem o som pela caixa de processamento (USB). Controladores Move e rastreio total precisam de hardware/software extra. O adaptador do PSVR2 não serve para o PSVR da PS4.
- O **PSVR2** é oficialmente suportado no PC pela Sony, mas precisa do **adaptador PlayStation VR2 para PC** (vendido à parte) e de um cabo **DisplayPort 1.4** (não incluído). No PC perde HDR, seguimento dos olhos, vibração do headset e gatilhos adaptativos.
- A app só aceita ligações de `127.0.0.1` (o teu próprio PC). Não envia dados pessoais. Só se liga ao GitHub (para consultar e descarregar versões novas) quando clicas no botão «Atualizar app».

## Desenvolvimento

```bat
py -3 psvr_pc.py --port 8765           :: abrir a app
py -3 psvr_pc.py --verificar           :: mostrar a verificação em JSON
py -3 psvr_pc.py --port 3000 --no-browser
```

Ficheiros: `psvr_pc.py` (servidor local e verificações), `web/` (interface), `iniciar.bat`, `criar_exe.bat`.

## Repositório

Este projeto está em: https://github.com/xsonicxpt1/psvr-no-pc
