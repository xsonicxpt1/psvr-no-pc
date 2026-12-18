# PSVR no PC

App de PC (Windows) para jogar os jogos VR do PC com um PlayStation VR.
Inclui guias passo a passo para o **PSVR original** e para o **PSVR2**, verificaÃ§Ã£o do PC e respostas a problemas comuns.

## Como usar

1. Instala o [Python 3](https://www.python.org/downloads/) (marca Â«Add python.exe to PATHÂ»).
2. Faz duplo clique em `iniciar.bat`.
3. A app abre numa janela prÃ³pria. Fecha a janela preta para parar a app.

TambÃ©m podes criar um executÃ¡vel `PSVR no PC.exe` (sem precisar de Python): faz duplo clique em `criar_exe.bat`.
O executÃ¡vel fica na pasta `dist`.

Para instalar sem Python, descarrega o instalador `PSVR-no-PC-Setup.exe` na pÃ¡gina de [Releases](https://github.com/xsonicxpt1/psvr-no-pc/releases).

## O que a app faz

- **Guia PSVR** (original, com caixa de processamento): passos com iVRy ou Trinus PSVR, ligaÃ§Ãµes e checklist que fica guardada.
- **Guia PSVR2**: passos com o adaptador oficial da Sony, SteamVR e a app PlayStation VR2.
- **Verificar PC**: testa Windows, RAM, placa grÃ¡fica, Bluetooth, Steam, SteamVR, iVRy/Trinus, app PSVR2 e dispositivos PlayStation VR ligados por USB.
- **Copiar relatÃ³rio**: na vista Â«Verificar PCÂ», o botÃ£o Â«Copiar relatÃ³rioÂ» copia o resultado da Ãºltima verificaÃ§Ã£o para a Ã¡rea de transferÃªncia, pronto a colar quando pedires ajuda. O relatÃ³rio Ã© texto simples e inclui:
  - o tÃ­tulo e a data/hora da verificaÃ§Ã£o;
  - a plataforma e o resumo (quantos OK, avisos, falhas e informaÃ§Ãµes);
  - cada grupo de verificaÃ§Ãµes (Sistema, Steam e apps, Dispositivos) com o tÃ­tulo, o estado, o valor e a dica de cada item.
  O botÃ£o sÃ³ fica ativo depois de fazeres uma verificaÃ§Ã£o.
- **Problemas**: soluÃ§Ãµes para os erros mais comuns, incluindo onde estÃ¡ o log de arranque e o que enviar quando a app nÃ£o abre. A entrada Â«A app nÃ£o abreÂ» tem o botÃ£o Â«Abrir pasta do logÂ», que abre `%APPDATA%\psvr-no-pc` no Explorador do Windows.
- BotÃµes que abrem o Steam, o SteamVR, as pÃ¡ginas oficiais, as definisÃ§Ãµes de ecrÃ£/Bluetooth do Windows e a pasta do log.

## Se a app nÃ£o arrancar (registo de erros)

O executÃ¡vel criado com `criar_exe.bat` nÃ£o tem janela de consola. Se falhar ao arrancar, os detalhes ficam no ficheiro:

`%APPDATA%QqÁÍÙÈµ¹¼µÁq…ÉÉ…¹ÅÕ”¹±½€((¡A½È•á•µÁ±¼èéqUÍ•ÉÍq=}Ñ•Õ}¹½µ•qÁÁ…Ñ…qI½…µ¥¹qÁÍÙÈµ¹¼µÁq…ÉÉ…¹ÅÕ”¹±½€¸¤9¼]¥¹‘½İÌ…Á…É•”Ñ…µ‹¥´Õµ„…¥á„‘”µ•¹Í…•´½´•ÍÍ”…µ¥¹¡¼¸9„Ù¥ÍÑ„ƒ
­AÉ½‰±•µ…Ï
ì°¼‰½Ó¼ƒ
­‰É¥ÈÁ…ÍÑ„‘¼±½Ÿ
ì…‰É”•ÍÍ„Á…ÍÑ„¹¼áÁ±½É…‘½È‘¼]¥¹‘½İÌ¸()<±½œÕ…É‘„°½´‘…Ñ„”¡½É„°…‘„…ÉÉ…¹ÅÕ”°½Ì•ÉÉ½Ì»¼…Á…¹¡…‘½Ì°…Ì™…±¡…Ì…¼ÑÉ…Ñ…ÈÁ•‘¥‘½Ì”…Ì™…±¡…Ì¹„Ù•É¥™¥‡Ÿ¼‘¼A¸EÕ…¹‘¼Á…ÍÍ„‘”€ÔÄÈ-°<™¥¡•¥É¼…¹Ñ•É¥½È™¥„Õ…É‘…‘¼½µ¼…ÉÉ…¹ÅÕ”¹…¹Ñ•É¥½È¹±½€¸…ÁÀÑ…µ‹¥´•ÍÉ•Ù”•ÍÑ”±½œÅÕ…¹‘¼ƒ¤¥¹¥¥…‘„½´¥¹¥¥…È¹‰…Ñ€½Ô½´ÁåÑ¡½¸ÁÍÙÉ}ÁŒ¹Áå€¸((ŒŒ…Ñ½Ì¥µÁ½ÉÑ…¹Ñ•Ì((´€<€¨©AMYH½É¥¥¹…°¨¨»¼Ñ•´ÍÕÁ½ÉÑ”½™¥¥…°‘„M½¹ä¹¼A¸AÉ•¥Í„‘”Í½™Ñİ…É”‘”Ñ•É•¥É½Ì°½µ¼¼¥YIä€¡Á…¼°¹„MÑ•…´¤½Ô¼QÉ¥¹ÕÌAMYH¸<Ù¥Í½È“„¥µ…•´”½É¥•¹Ñ‡Ÿ¼ì½¹ÑÉ½±…‘½É•Ì5½Ù””É…ÍÑÉ•¥¼Ñ½Ñ…°ÁÉ•¥Í…´‘”¡…É‘İ…É”½Í½™Ñİ…É”•áÑÉ„¸(´€<€¨©AMYHÈ¨¨ƒ¤½™¥¥…±µ•¹Ñ”ÍÕÁ½ÉÑ…‘¼¹¼AÁ•±„M½¹ä°µ…ÌÁÉ•¥Í„‘¼€¨©…‘…ÁÑ…‘½ÈA±…åMÑ…Ñ¥½¸YHÈÁ…É„A¨¨€¡Ù•¹‘¥‘¼ƒ€Á…ÉÑ”¤”‘”Õ´…‰¼€¨©¥ÍÁ±…åA½ÉĞ€Ä¸Ğ¨¨€¡»¼¥¹±×µ‘¼¤¸9¼AÁ•É‘”!H°Í•Õ¥µ•¹Ñ¼‘½Ì½±¡½Ì°Ù¥‰É‡Ÿ¼‘¼¡•…‘Í•Ğ”…Ñ¥±¡½Ì…‘…ÁÑ…Ñ¥Ù½Ì¸(´€…ÁÀÏÌÍ”±¥„„€ÄÈÜ¸À¸À¸Å€€¡¼Ñ•ÔÁËÍÁÉ¥¼A¤¸;¼•¹Ù¥„‘…‘½ÌÁ…É„„¥¹Ñ•É¹•Ğ¸((ŒŒ•Í•¹Ù½±Ù¥µ•¹Ñ¼()‰…Ğ)Áä€´ÌÁÍÙÉ}ÁŒ¹Áä€´µÁ½ÉĞ€àÜØÔ€€€€€€€€€€€èè…‰É¥È„…ÁÀ)Áä€´ÌÁÍÙÉ}ÁŒ¹Áä€´µÙ•É¥™¥…È€€€€€€€€€€€èèµ½ÍÑÉ…È„Ù•É¥™¥‡Ÿ¼•´)M=8)Áä€´ÌÁÍÙÉ}ÁŒ¹Áä€´µÁ½ÉĞ€ÌÀÀÀ€´µ¹¼µ‰É½İÍ•È)€()¥¡•¥É½ÌèÁÍÙÉ}ÁŒ¹Áå€€¡Í•ÉÙ¥‘½È±½…°”Ù•É¥™¥‡ŸÕ•Ì¤°İ•ˆ½€€¡¥¹Ñ•É™…”¤°¥¹¥¥…È¹‰…Ñ€°É¥…É}•á”¹‰…Ñ€¸((ŒŒI•Á½Í¥ÓÍÉ¥¼()ÍÑ”ÁÉ½©•Ñ¼•ÍÓ„•´è¡ÑÑÁÌè¼½¥Ñ¡Õˆ¹½´½áÍ½¹¥áÁĞÄ½ÁÍÙÈµ¹¼µÁŒ(