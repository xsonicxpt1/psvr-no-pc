#!/usr/bin/env python3
"""PSVR no PC - centro de controlo local para usar o PlayStation VR num PC.

A app corre um servidor local (apenas 127.0.0.1), abre a interface no
navegador em modo de janela de app e expõe uma API simples para:
  - guardar o progresso dos guias;
  - verificar o PC (Windows) para PSVR e PSVR2;
  - abrir o Steam, o SteamVR e páginas oficiais;
  - descarregar e instalar a nova versão da app a partir do GitHub.

Usa apenas a biblioteca padrão do Python 3.8+.
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import urllib.error
import urllib.request
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

APP_NOME = "PSVR no PC"
VERSAO = "1.10.0"
PORTA_BASE = 8765

# Repositório público no GitHub, de onde vêm as versões novas.
REPO_GITHUB = "xsonicxpt1/psvr-no-pc"
URL_ULTIMA_RELEASE = f"https://api.github.com/repos/{REPO_GITHUB}/releases/latest"
NOME_INSTALADOR = "PSVR-no-PC-Setup.exe"

# Ações que a interface pode pedir para abrir. Só esta lista é aceite.
ACOES = {
    "steam": "steam://open/main",
    "steam-install": "https://store.steampowered.com/about/",
    "steamvr": "steam://rungameid/250820",
    "steamvr-store": "https://store.steampowered.com/app/250820/",
    "ivry-store": "https://store.steampowered.com/app/1005971/iVRy_Driver_for_SteamVR_PSVR_Premium_Edition/",
    "ivry-lite": "https://store.steampowered.com/app/992490/iVRy_Driver_for_SteamVR/",
    "trinus": "https://trinusvr.com/downloads/trinuspsvr/",
    "psvr2-app": "steam://rungameid/2580190",
    "psvr2-store": "https://store.steampowered.com/app/2580190/",
    "psvr2-adapter": "https://direct.playstation.com/en-us/buy-accessories/playstationvr2-pc-adapter",
    "psvr2-support": "https://www.playstation.com/en-us/support/hardware/psvr2/",
    "display": "ms-settings:display",
    "bluetooth": "ms-settings:bluetooth",
    "sound": "ms-settings:sound",
    "jogo-senza-peso": "https://store.steampowered.com/app/496190/",
    "jogo-allumette": "https://store.steampowered.com/app/460850/",
    "jogo-invasion": "https://store.steampowered.com/app/503630/",
    "jogo-vrchat": "https://store.steampowered.com/app/438100/",
    "jogo-warthunder": "https://store.steampowered.com/app/236390/",
    "jogo-colosse": "https://store.steampowered.com/app/464540/",
    "jogo-buzz-aldrin": "https://store.steampowered.com/app/608000/",
    "jogo-poly-runner": "https://store.steampowered.com/app/462910/",
    "jogo-vr-flush": "https://store.steampowered.com/app/866540/",
    "jogo-deovr": "https://store.steampowered.com/app/837380/",
}

# Ações que abrem uma pasta local (não um URL nem um URI).
ACOES_PASTA = ("pasta-log",)

# Ações especiais: fecham e voltam a abrir um programa.
ACOES_ESPECIAIS = ("reiniciar-steamvr", "config-area-steamvr")

_cadeado = threading.Lock()


def pasta_web() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / "web"  # type: ignore[attr-defined]
    return Path(__file__).resolve().parent / "web"


def pasta_dados() -> Path:
    candidatos: list[Path] = []
    for variavel in ("APPDATA", "XDG_CONFIG_HOME"):
        base = os.environ.get(variavel)
        if base:
            candidatos.append(Path(base) / "psvr-no-pc")
    candidatos.append(Path.home() / ".config" / "psvr-no-pc")
    candidatos.append(Path(tempfile.gettempdir()) / "psvr-no-pc")
    for pasta in candidatos:
        try:
            pasta.mkdir(parents=True, exist_ok=True)
            return pasta
        except Exception:
            continue
    return Path(tempfile.gettempdir())


def ficheiro_estado() -> Path:
    return pasta_dados() / "estado.json"


def ficheiro_log() -> Path:
    return pasta_dados() / "arranque.log"


def registar_log(mensagem: str) -> None:
    """Acrescenta uma linha ao log de arranque. Nunca levanta exceções."""
    try:
        caminho = ficheiro_log()
        try:
            if caminho.exists() and caminho.stat().st_size > 512 * 1024:
                caminho.replace(caminho.with_name("arranque.anterior.log"))
        except Exception:
            pass
        linha = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {mensagem.rstrip()}\n"
        with _cadeado:
            with caminho.open("a", encoding="utf-8") as f:
                f.write(linha)
    except Exception:
        pass


def avisar_erro_fatal(mensagem: str) -> None:
    """No Windows mostra uma caixa de mensagem (com --windowed não há consola)."""
    if os.name == "nt":
        try:
            ctypes.windll.user32.MessageBoxW(0, mensagem, APP_NOME, 0x10)
        except Exception:
            pass


# ---------------------------------------------------------------------------
# Estado dos guias (checklists)
# ---------------------------------------------------------------------------

def ler_estado() -> dict:
    estado = {"psvr": [], "psvr2": []}
    try:
        with _cadeado:
            dados = json.loads(ficheiro_estado().read_text(encoding="utf-8"))
        if isinstance(dados, dict):
            for chave in estado:
                valor = dados.get(chave)
                if isinstance(valor, list):
                    estado[chave] = [str(v) for v in valor]
    except Exception:
        pass
    return estado


def guardar_estado(novo: dict) -> dict:
    estado = ler_estado()
    for chave in estado:
        valor = novo.get(chave)
        if isinstance(valor, list):
            estado[chave] = [str(v) for v in valor][:100]
    with _cadeado:
        ficheiro_estado().write_text(json.dumps(estado, ensure_ascii=False, indent=2), encoding="utf-8")
    return estado


# ---------------------------------------------------------------------------
# Ações externas
# ---------------------------------------------------------------------------

def abrir_chave(chave: str) -> tuple[bool, str]:
    if chave in ACOES_PASTA:
        if os.name != "nt":
            return False, "Esta ação só está disponível no Windows."
        try:
            pasta = pasta_dados()
            pasta.mkdir(parents=True, exist_ok=True)
            os.startfile(str(pasta))  # type: ignore[attr-defined]
            return True, ""
        except Exception:
            return False, "Não consegui abrir a pasta do log."

    if chave == "reiniciar-steamvr":
        if os.name != "nt":
            return False, "Esta ação só está disponível no Windows."
        for nome in ("vrmonitor.exe", "vrserver.exe", "vrcompositor.exe", "vrwebhelper.exe",
                     "vrdashboard.exe", "vrstartup.exe", "vrserverhelper.exe"):
            try:
                subprocess.run(["taskkill", "/F", "/IM", nome], capture_output=True, timeout=10,
                               creationflags=_criar_flag_sem_janela())
            except Exception:
                pass
        time.sleep(1.5)
        try:
            os.startfile("steam://rungameid/250820")  # type: ignore[attr-defined]
            return True, "SteamVR fechado e a abrir de novo."
        except Exception:
            return False, "Fechei o SteamVR, mas não consegui abri-lo. Inicia-o pelo Steam."

    if chave == "config-area-steamvr":
        if os.name != "nt":
            return False, "Esta ação só está disponível no Windows."
        candidatos = (
            Path("steamapps") / "common" / "SteamVR" / "tools" / "steamvr_room_setup" / "win64" / "steamvr_room_setup.exe",
            Path("steamapps") / "common" / "SteamVR" / "bin" / "win64" / "vrsetup.exe",
        )
        for lib in bibliotecas_steam():
            for rel in candidatos:
                exe = lib / rel
                if exe.exists():
                    try:
                        os.startfile(str(exe))  # type: ignore[attr-defined]
                        return True, "A abrir a configuração da área do SteamVR."
                    except Exception:
                        return False, "Não consegui abrir a configuração da área do SteamVR."
        return False, "Não encontrei a configuração da área. Abre o SteamVR e usa o menu do SteamVR > Configuração da área."

    alvo = ACOES.get(chave)
    if not alvo:
        return False, "Ação desconhecida."

    if alvo.startswith("ms-settings:") and os.name != "nt":
        return False, "Esta ação só está disponível no Windows."

    if os.name == "nt":
        try:
            os.startfile(alvo)  # type: ignore[attr-defined]
            return True, ""
        except Exception:
            if alvo.startswith("http"):
                webbrowser.open(alvo)
                return True, ""
            if alvo.startswith("steam://"):
                return False, "Não consegui abrir o Steam. Confirma que o Steam está instalado."
            return False, "Não consegui abrir este destino."

    if alvo.startswith("steam://"):
        return False, "O Steam só pode ser aberto no Windows."
    abridor = "open" if sys.platform == "darwin" else "xdg-open"
    if shutil.which(abridor):
        subprocess.Popen([abridor, alvo], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True, ""
    if alvo.startswith("http"):
        webbrowser.open(alvo)
        return True, ""
    return False, "Não encontrei uma aplicação para abrir este destino."


# ---------------------------------------------------------------------------
# Atualização da app (GitHub Releases)
# ---------------------------------------------------------------------------

class ErroAtualizacao(Exception):
    pass


def _versao_numero(texto: str) -> tuple[int, ...] | None:
    """Converte «v1.6.0» ou «1.6.0» em (1, 6, 0). Devolve None se não for válida."""
    m = re.fullmatch(r"v?(\d+(?:\.\d+)*)", (texto or "").strip())
    if not m:
        return None
    return tuple(int(parte) for parte in m.group(1).split("."))


def _pedido_github(url: str, timeout: int = 15):
    pedido = urllib.request.Request(url, headers={
        "User-Agent": f"PSVR-no-PC/{VERSAO}",
        "Accept": "application/vnd.github+json",
    })
    return urllib.request.urlopen(pedido, timeout=timeout)


def _erro_rede(erro: Exception) -> str:
    if isinstance(erro, urllib.error.HTTPError):
        return f"O GitHub respondeu com o erro {erro.code}. Tenta outra vez mais tarde."
    return "Sem ligação ao GitHub. Confirma a internet e tenta outra vez."


def consultar_atualizacao() -> dict:
    """Consulta a última release no GitHub. Nunca levanta exceções."""
    resultado = {
        "versao_atual": VERSAO,
        "versao_nova": None,
        "disponivel": False,
        "url": "",
        "tamanho": 0,
        "sha256": "",
        "erro": "",
    }
    try:
        with _pedido_github(URL_ULTIMA_RELEASE, timeout=10) as resp:
            dados = json.loads(resp.read(1_000_000).decode("utf-8"))
        if not isinstance(dados, dict):
            raise ErroAtualizacao("Resposta inválida do GitHub.")
        nova = _versao_numero(str(dados.get("tag_name") or ""))
        atual = _versao_numero(VERSAO)
        if not nova or not atual:
            raise ErroAtualizacao("A release do GitHub tem uma versão inválida.")
        resultado["versao_nova"] = ".".join(str(n) for n in nova)
        if nova <= atual:
            return resultado
        asset = None
        for item in dados.get("assets") or []:
            if isinstance(item, dict) and item.get("name") == NOME_INSTALADOR:
                asset = item
                break
        if not asset:
            raise ErroAtualizacao("A nova versão não tem instalador para Windows.")
        url = str(asset.get("browser_download_url") or "")
        if not url.startswith(f"https://github.com/{REPO_GITHUB}/releases/download/"):
            raise ErroAtualizacao("O endereço do instalador não é válido.")
        resultado["url"] = url
        try:
            resultado["tamanho"] = int(asset.get("size") or 0)
        except (TypeError, ValueError):
            resultado["tamanho"] = 0
        digest = str(asset.get("digest") or "")
        if digest.lower().startswith("sha256:"):
            resultado["sha256"] = digest[7:].strip().lower()
        resultado["disponivel"] = True
    except ErroAtualizacao as erro:
        resultado["erro"] = str(erro)
    except Exception as erro:
        resultado["erro"] = _erro_rede(erro)
    return resultado


def _descarregar_instalador(info: dict) -> tuple[Path | None, str]:
    pasta = Path(tempfile.gettempdir()) / "psvr-no-pc-update"
    try:
        if pasta.exists():
            shutil.rmtree(pasta, ignore_errors=True)
        pasta.mkdir(parents=True, exist_ok=True)
    except Exception:
        return None, "Não consegui preparar a pasta para a atualização."
    destino = pasta / NOME_INSTALADOR
    resumo = hashlib.sha256()
    total = 0
    try:
        with _pedido_github(info["url"], timeout=30) as resp, destino.open("wb") as saida:
            while True:
                bloco = resp.read(64 * 1024)
                if not bloco:
                    break
                total += len(bloco)
                if total > 300 * 1024 * 1024:
                    raise ErroAtualizacao("O instalador é demasiado grande.")
                resumo.update(bloco)
                saida.write(bloco)
    except ErroAtualizacao as erro:
        shutil.rmtree(pasta, ignore_errors=True)
        return None, str(erro)
    except Exception as erro:
        shutil.rmtree(pasta, ignore_errors=True)
        return None, _erro_rede(erro)
    if info.get("tamanho") and total != info["tamanho"]:
        shutil.rmtree(pasta, ignore_errors=True)
        return None, "O download ficou incompleto. Tenta outra vez."
    if info.get("sha256") and resumo.hexdigest().lower() != info["sha256"]:
        shutil.rmtree(pasta, ignore_errors=True)
        return None, "O instalador transferido não é válido. Tenta outra vez."
    return destino, ""


def _fechar_para_instalar(servidor) -> None:
    time.sleep(1.2)
    try:
        servidor.shutdown()
    except Exception:
        pass


def instalar_atualizacao(servidor=None) -> dict:
    """Descarrega o instalador da última release, confirma-o e abre-o em modo silencioso."""
    info = consultar_atualizacao()
    if info["erro"]:
        return {"ok": False, "mensagem": info["erro"], "versao": ""}
    if not info["disponivel"]:
        return {"ok": False, "mensagem": f"Já tens a versão mais recente ({VERSAO}).", "versao": info["versao_atual"]}
    nova = info["versao_nova"]
    if os.name != "nt":
        return {"ok": False, "mensagem": "A instalação automática só está disponível no Windows.", "versao": nova}
    instalador, erro = _descarregar_instalador(info)
    if not instalador:
        return {"ok": False, "mensagem": erro, "versao": nova}
    try:
        subprocess.Popen(
            [str(instalador), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART",
             "/CLOSEAPPLICATIONS", "/FORCECLOSEAPPLICATIONS"],
            close_fds=True,
            creationflags=getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
        )
    except Exception:
        registar_log("ERRO AO ABRIR O INSTALADOR\n" + traceback.format_exc())
        return {"ok": False, "mensagem": "Não consegui abrir o instalador.", "versao": nova}
    registar_log(f"Atualização descarregada ({VERSAO} -> {nova}). A fechar a app para instalar.")
    if servidor is not None:
        threading.Thread(target=_fechar_para_instalar, args=(servidor,), daemon=True).start()
    return {"ok": True, "mensagem": f"A instalar a versão {nova}… A app vai fechar e abrir de novo.", "versao": nova}


# ---------------------------------------------------------------------------
# Verificação do PC
# ---------------------------------------------------------------------------

def _criar_flag_sem_janela() -> int:
    return 0x08000000 if os.name == "nt" else 0


def correr_powershell(script: str, timeout: int = 25) -> str:
    if os.name != "nt":
        return ""
    comando = [
        "powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
        "-Command", "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; " + script,
    ]
    try:
        r = subprocess.run(
            comando, capture_output=True, text=True, timeout=timeout,
            encoding="utf-8", errors="replace", creationflags=_criar_flag_sem_janela(),
        )
        return r.stdout.strip() if r.returncode == 0 else ""
    except Exception:
        return ""


def _ram_gb() -> float | None:
    if os.name == "nt":
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]
        try:
            m = MEMORYSTATUSEX()
            m.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
                return round(m.ullTotalPhys / 1024 ** 3, 1)
        except Exception:
            pass
    try:
        with open("/proc/meminfo", encoding="utf-8") as f:
            for linha in f:
                if linha.startswith("MemTotal:"):
                    return round(int(linha.split()[1]) / 1024 ** 2, 1)
    except Exception:
        pass
    return None


def _contar_monitores() -> int | None:
    if os.name != "nt":
        return None
    try:
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        total = [0]
        prototipo = ctypes.WINFUNCTYPE(
            ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p,
            ctypes.POINTER(wintypes.RECT), ctypes.c_void_p,
        )

        def contador(hmonitor, hdc, rect, dados):
            total[0] += 1
            return True

        user32.EnumDisplayMonitors(0, 0, prototipo(contador), 0)
        return total[0] or None
    except Exception:
        return None


def _ecras_detalhe() -> list[tuple[str, str]]:
    """Lista (fabricante, nome) dos ecrãs ligados, pelo WMI do Windows."""
    saida = correr_powershell(
        "Get-CimInstance -Namespace root\\wmi -ClassName WmiMonitorID -ErrorAction SilentlyContinue | "
        "ForEach-Object { $f = -join ($_.ManufacturerName | Where-Object { $_ -ne 0 } | ForEach-Object { [char]$_ }); "
        "$n = -join ($_.UserFriendlyName | Where-Object { $_ -ne 0 } | ForEach-Object { [char]$_ }); \"$f|$n\" }"
    )
    ecras: list[tuple[str, str]] = []
    for linha in saida.splitlines():
        if not linha.strip():
            continue
        fabricante, _, nome = linha.partition("|")
        ecras.append((fabricante.strip(), nome.strip()))
    return ecras


def _ecras_ativos() -> list[dict]:
    """Lista os ecrãs ativos no Windows (nome, posição, tamanho e se é o principal)."""
    saida = correr_powershell(
        "Add-Type -AssemblyName System.Windows.Forms; "
        "[System.Windows.Forms.Screen]::AllScreens | ForEach-Object { "
        "\"$($_.DeviceName)|$($_.Primary)|$($_.Bounds.X)|$($_.Bounds.Y)|$($_.Bounds.Width)|$($_.Bounds.Height)\" }"
    )
    ecras: list[dict] = []
    for linha in saida.splitlines():
        partes = [p.strip() for p in linha.strip().split("|")]
        if len(partes) != 6:
            continue
        try:
            ecras.append({
                "nome": partes[0],
                "principal": partes[1].lower() == "true",
                "x": int(partes[2]),
                "y": int(partes[3]),
                "largura": int(partes[4]),
                "altura": int(partes[5]),
            })
        except ValueError:
            continue
    return ecras


def _modo_ecras(ecras: list[dict]) -> str:
    """Devolve «Estender», «Duplicar» ou «Só um ecrã ativo» a partir dos retângulos dos ecrãs ativos."""
    if not ecras:
        return ""
    if len(ecras) == 1:
        return "Só um ecrã ativo"
    retangulos = {(e["x"], e["y"], e["largura"], e["altura"]) for e in ecras}
    if len(retangulos) == 1:
        return "Duplicar"
    return "Estender"


def _descrever_ecras(ecras: list[dict]) -> str:
    partes = []
    for indice, e in enumerate(ecras, 1):
        marca = "principal" if e["principal"] else "secundário"
        partes.append(f"ecrã {indice} {e['largura']}×{e['altura']} ({marca})")
    return "; ".join(partes)


def _psvr_entre_ecras_ativos(ecras: list[dict]) -> dict | None:
    """Escolhe o ecrã ativo que corresponde ao PSVR: 1920×1080 e não principal. Se não houver, o primeiro não principal."""
    if not ecras:
        return None
    for e in ecras:
        if not e["principal"] and e["largura"] == 1920 and e["altura"] == 1080:
            return e
    for e in ecras:
        if not e["principal"]:
            return e
    return None


def _som_parece_psvr(nome: str) -> bool:
    texto = (nome or "").lower()
    if any(k in texto for k in ("psvr", "ps vr", "playstation", "sony")):
        return True
    return "usb" in texto and any(k in texto for k in ("audio", "sound", "som"))


_SCRIPT_SOM_PREDEFINIDO = r'''
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;

public class PsvrAudio {
    [ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")] class MMDeviceEnumeratorComObject { }

    [Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IMMDeviceEnumerator {
        int EnumAudioEndpoints(int dataFlow, int stateMask, out IntPtr devices);
        int GetDefaultAudioEndpoint(int dataFlow, int role, out IMMDevice device);
    }

    [Guid("D666063F-1587-4E43-81F1-B948E807363F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IMMDevice {
        int Activate(ref Guid iid, int clsCtx, IntPtr activationParams, [MarshalAs(UnmanagedType.IUnknown)] out object iface);
        int OpenPropertyStore(int stgmAccess, out IPropertyStore properties);
    }

    [Guid("886d8eeb-8cf2-4446-8d02-cdba1dbdcf99"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IPropertyStore {
        int GetCount(out int count);
        int GetAt(int index, out PROPERTYKEY key);
        int GetValue(ref PROPERTYKEY key, out PROPVARIANT value);
    }

    [StructLayout(LayoutKind.Sequential)]
    struct PROPERTYKEY { public Guid fmtid; public int pid; }

    [StructLayout(LayoutKind.Sequential)]
    struct PROPVARIANT {
        public ushort vt;
        public ushort r1;
        public ushort r2;
        public ushort r3;
        public IntPtr p;
        public IntPtr p2;
    }

    public static string GetDefaultRenderName() {
        var enumerator = (IMMDeviceEnumerator)(new MMDeviceEnumeratorComObject());
        IMMDevice device;
        if (enumerator.GetDefaultAudioEndpoint(0, 0, out device) != 0 || device == null) return "";
        IPropertyStore store;
        if (device.OpenPropertyStore(0, out store) != 0 || store == null) return "";
        var key = new PROPERTYKEY { fmtid = new Guid("a45c254e-df1c-4efd-8020-67d146a850e0"), pid = 14 };
        PROPVARIANT value;
        if (store.GetValue(ref key, out value) != 0) return "";
        if (value.vt == 31 && value.p != IntPtr.Zero) return Marshal.PtrToStringUni(value.p);
        return "";
    }
}
"@
try {
    Write-Output ("NOME:" + [PsvrAudio]::GetDefaultRenderName())
} catch {
    Write-Output "NOME:"
}
'''


def _som_predefinido() -> str:
    """Nome do dispositivo de saída de som predefinido no Windows. Devolve "" se não o conseguir ler."""
    if os.name != "nt":
        return ""
    ficheiro = None
    try:
        ficheiro = Path(tempfile.gettempdir()) / f"psvr-no-pc-som-{os.getpid()}.ps1"
        ficheiro.write_text(_SCRIPT_SOM_PREDEFINIDO, encoding="utf-8")
        r = subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(ficheiro)],
            capture_output=True, text=True, timeout=25, encoding="utf-8", errors="replace",
            creationflags=_criar_flag_sem_janela(),
        )
        for linha in r.stdout.splitlines():
            if linha.startswith("NOME:"):
                return linha[5:].strip()
        return ""
    except Exception:
        return ""
    finally:
        if ficheiro is not None:
            try:
                ficheiro.unlink()
            except Exception:
                pass


def caminho_steam() -> Path | None:
    if os.name != "nt":
        return None
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as chave:
            valor, _ = winreg.QueryValueEx(chave, "SteamPath")
            caminho = Path(valor)
            if caminho.exists():
                return caminho
    except Exception:
        pass
    for base in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles")):
        if not base:
            continue
        caminho = Path(base) / "Steam"
        if caminho.exists():
            return caminho
    return None


def bibliotecas_steam() -> list[Path]:
    libs: list[Path] = []
    steam = caminho_steam()
    if not steam:
        return libs
    libs.append(steam)
    vdf = steam / "steamapps" / "libraryfolders.vdf"
    try:
        texto = vdf.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r'"path"\s+"([^"]+)"', texto):
            caminho = Path(m.group(1).replace("\\\\", "\\"))
            if caminho.exists() and caminho not in libs:
                libs.append(caminho)
    except Exception:
        pass
    return libs


def encontrar_app_steam(appid: int, nomes_pasta: tuple[str, ...] = ()) -> Path | None:
    for lib in bibliotecas_steam():
        if (lib / "steamapps" / f"appmanifest_{appid}.acf").exists():
            return lib / "steamapps" / "common"
        for nome in nomes_pasta:
            caminho = lib / "steamapps" / "common" / nome
            if caminho.exists():
                return caminho
    return None


def app_instalado_steam(appid: int) -> bool:
    for lib in bibliotecas_steam():
        if (lib / "steamapps" / f"appmanifest_{appid}.acf").exists():
            return True
    return False


def drivers_openvr() -> list[str]:
    if os.name != "nt":
        return []
    ficheiro = Path(os.environ.get("LOCALAPPDATA", "")) / "openvr" / "openvrpaths.vrpath"
    try:
        dados = json.loads(ficheiro.read_text(encoding="utf-8", errors="ignore"))
        return [str(x) for x in dados.get("external_drivers", [])]
    except Exception:
        return []


# ---------------------------------------------------------------------------
# Diagnóstico do log do SteamVR
# ---------------------------------------------------------------------------

# Cada regra procura um problema conhecido nas linhas do log. A chave (quando
# existe) indica o botão de ação que a interface pode mostrar.
REGRAS_LOG_STEAMVR: list[dict] = [
    {
        "padrao": r"ivry.*(licen[cs]e|trial|demo|not registered|unlicensed|expired)|"
                  r"(licen[cs]e|trial|demo|unlicensed|expired).*ivry",
        "titulo": "iVRy sem licença ou em demonstração",
        "causa": "O iVRy está a correr em versão Lite/demonstração ou a licença não foi aceite.",
        "solucao": "Abre o iVRy pelo Steam, confirma a licença Premium (ou usa a versão Lite com as limitações) e reinicia o SteamVR.",
        "chave": "ivry-store",
        "rotulo": "iVRy PSVR (Steam)",
    },
    {
        "padrao": r"(fail(ed)?|error|unable|could not|couldn't|cannot).{0,60}driver|"
                  r"driver.{0,40}(fail(ed)?|error|not loaded|rejected|missing)",
        "titulo": "Um driver do SteamVR não carregou",
        "causa": "O SteamVR não conseguiu carregar um driver (por exemplo, o iVRy ou o Trinus).",
        "solucao": "Abre o iVRy ou o Trinus pelo Steam com o visor ligado, atualiza-o e reinicia o SteamVR. Se o erro continuar, reinstala o driver.",
        "chave": "steam",
        "rotulo": "Abrir Steam",
    },
    {
        "padrao": r"(could not|couldn't|unable to|cannot|can't|failed to)\s+"
                  r"(find|detect|locate|connect|initiali[sz]e).{0,40}(hmd|headset|psvr|playstation\s*vr)|"
                  r"(hmd|headset|psvr|playstation\s*vr).{0,40}(not found|not detected|not connected|missing|offline)|"
                  r"no\s+(hmd|headset|psvr)\s*(found|detected|connected)",
        "titulo": "O SteamVR não encontrou o visor",
        "causa": "O SteamVR arrancou, mas não detetou o PSVR.",
        "solucao": "Confirma o HDMI para a entrada «HDMI PS4» da caixa, o USB da caixa ao PC e o visor ligado à caixa. Liga o visor pelo comando, abre o iVRy e reinicia o SteamVR.",
        "chave": "reiniciar-steamvr",
        "rotulo": "Reiniciar SteamVR",
    },
    {
        "padrao": r"usb.{0,50}(fail(ed)?|error|disconnect|not found|not detected|unable|cannot|timeout)|"
                  r"(fail(ed)?|error|disconnect|cannot|unable).{0,40}usb",
        "titulo": "Erro na ligação USB da caixa",
        "causa": "O log indica uma falha no USB. A caixa de processamento usa o USB para o som e para o visor.",
        "solucao": "Liga o cabo USB da caixa diretamente a uma porta USB do PC, sem hub nem extensão. Troca de porta e de cabo. Volta a ligar a caixa à corrente e reinicia o SteamVR.",
        "chave": "",
        "rotulo": "",
    },
    {
        "padrao": r"(hdmi|display|monitor|edid).{0,50}(fail(ed)?|error|not found|not detected|not connected|no signal|unable|cannot)|"
                  r"(fail(ed)?|error|unable|cannot).{0,40}(display|monitor|hdmi)",
        "titulo": "Problema com o ecrã do PSVR",
        "causa": "O SteamVR não conseguiu usar o ecrã do PSVR. O visor aparece no Windows como um segundo ecrã 1920×1080.",
        "solucao": "Confirma que o HDMI da caixa vai direto à placa gráfica (entrada «HDMI PS4»). Nas definições de ecrã, escolhe «Estender» e deixa o monitor normal como principal. Reinicia o SteamVR.",
        "chave": "display",
        "rotulo": "Definições de ecrã",
    },
    {
        "padrao": r"vr_?init|openvr.{0,30}(fail(ed)?|error|init)|"
                  r"(fail(ed)?|error).{0,30}(init|start).{0,20}(openvr|steamvr)",
        "titulo": "O SteamVR não conseguiu iniciar",
        "causa": "O arranque do SteamVR falhou antes de abrir o visor.",
        "solucao": "Fecha o SteamVR, abre o iVRy pelo Steam e tenta outra vez. Se continuar, reinicia o PC com a caixa ligada.",
        "chave": "reiniciar-steamvr",
        "rotulo": "Reiniciar SteamVR",
    },
    {
        "padrao": r"already running|another instance|already in use",
        "titulo": "O SteamVR já estava a correr",
        "causa": "O SteamVR já estava aberto quando o iVRy ou o jogo tentou iniciá-lo.",
        "solucao": "Fecha o SteamVR e volta a abri-lo. Podes usar o botão «Reiniciar SteamVR».",
        "chave": "reiniciar-steamvr",
        "rotulo": "Reiniciar SteamVR",
    },
    {
        "padrao": r"(d3d|direct3d|vulkan|dxgi).{0,50}(fail(ed)?|error|unable|cannot|not support)|"
                  r"(fail(ed)?|error|unable).{0,40}(d3d|direct3d|vulkan|dxgi)",
        "titulo": "A placa gráfica não iniciou o modo VR",
        "causa": "O SteamVR não conseguiu criar a imagem com a placa gráfica.",
        "solucao": "Atualiza o driver da placa gráfica (NVIDIA/AMD), liga o monitor e o PSVR à placa gráfica (não à placa-mãe) e reinicia o SteamVR.",
        "chave": "",
        "rotulo": "",
    },
    {
        "padrao": r"(playstation camera|ps camera|camera|move controller|psmove).{0,50}"
                  r"(not found|not detected|fail(ed)?|error|unable|cannot)",
        "titulo": "Câmara PlayStation ou controladores Move não encontrados",
        "causa": "O SteamVR não encontrou a câmara PlayStation ou os controladores Move.",
        "solucao": "Confirma que a câmara está ligada por USB (com adaptador) e que os controladores Move estão ligados. Para os usar no PC precisas do Driver4VR. Sem eles, usa um comando (gamepad).",
        "chave": "",
        "rotulo": "",
    },
    {
        "padrao": r"openvrpaths|could not (load|find).{0,30}(config|runtime)",
        "titulo": "Configuração do SteamVR em falta",
        "causa": "O SteamVR não conseguiu ler a configuração do runtime (openvrpaths).",
        "solucao": "Abre o SteamVR pelo Steam uma vez e volta a tentar. Se o erro continuar, reinstala o SteamVR na Steam.",
        "chave": "steamvr",
        "rotulo": "Iniciar SteamVR",
    },
]


def _limpar_linha_log(linha: str, limite: int = 180) -> str:
    texto = " ".join(linha.split())
    if len(texto) > limite:
        texto = texto[: limite - 1].rstrip() + "…"
    return texto


def analisar_log_steamvr(texto: str) -> list[dict]:
    """Procura no texto do log do SteamVR causas prováveis. Devolve até 5 diagnósticos, do mais recente para o mais antigo."""
    linhas = texto.splitlines()
    achados: list[tuple[int, dict]] = []
    for regra in REGRAS_LOG_STEAMVR:
        try:
            regex = re.compile(regra["padrao"], re.IGNORECASE)
        except re.error:
            continue
        for indice in range(len(linhas) - 1, -1, -1):
            linha = linhas[indice]
            if regex.search(linha):
                achados.append((indice, {
                    "titulo": regra["titulo"],
                    "causa": regra["causa"],
                    "solucao": regra["solucao"],
                    "chave": regra["chave"],
                    "rotulo": regra["rotulo"],
                    "trecho": _limpar_linha_log(linha),
                }))
                break
    if not achados:
        # Último recurso: mostrar a última linha com «error», «fatal» ou «critical».
        for indice in range(len(linhas) - 1, -1, -1):
            linha = linhas[indice]
            if re.search(r"\b(error|fatal|critical)\b", linha, re.IGNORECASE):
                achados.append((indice, {
                    "titulo": "Erro no log do SteamVR",
                    "causa": "O log tem uma mensagem de erro que a app não reconhece.",
                    "solucao": "Copia o texto do log e pede ajuda. Envia também o relatório da verificação (botão «Copiar relatório» na vista «Verificar PC»).",
                    "chave": "",
                    "rotulo": "",
                    "trecho": _limpar_linha_log(linha),
                }))
                break
    achados.sort(key=lambda par: par[0], reverse=True)
    return [item for _, item in achados[:5]]


def _pastas_steamvr() -> list[Path]:
    pastas: list[Path] = []
    if os.name == "nt":
        ficheiro = Path(os.environ.get("LOCALAPPDATA", "")) / "openvr" / "openvrpaths.vrpath"
        try:
            dados = json.loads(ficheiro.read_text(encoding="utf-8", errors="ignore"))
            for item in dados.get("runtime") or []:
                pasta = Path(str(item))
                if pasta.exists() and pasta not in pastas:
                    pastas.append(pasta)
        except Exception:
            pass
    for lib in bibliotecas_steam():
        pasta = lib / "steamapps" / "common" / "SteamVR"
        if pasta.exists() and pasta not in pastas:
            pastas.append(pasta)
    return pastas


def caminho_log_steamvr() -> Path | None:
    """Encontra o log do SteamVR (vrserver.txt) nas pastas do SteamVR."""
    for pasta in _pastas_steamvr():
        for rel in (
            ("bin", "win64", "vrserver.txt"),
            ("bin", "win64", "vrserver.previous.txt"),
            ("bin", "win64", "vrmonitor.txt"),
        ):
            ficheiro = pasta.joinpath(*rel)
            if ficheiro.is_file():
                return ficheiro
    return None


def _ler_fim_ficheiro(caminho: Path, limite: int = 300 * 1024) -> str:
    with caminho.open("rb") as f:
        f.seek(0, 2)
        tamanho = f.tell()
        f.seek(max(0, tamanho - limite))
        dados = f.read()
    return dados.decode("utf-8", errors="replace")


def ler_log_steamvr() -> dict:
    """Lê o log do SteamVR e devolve a causa provável e a solução. Nunca levanta exceções."""
    resultado = {
        "disponivel": os.name == "nt",
        "encontrado": False,
        "caminho": "",
        "ficheiro": "",
        "quando": "",
        "linhas": 0,
        "itens": [],
        "mensagem": "",
    }
    if os.name != "nt":
        resultado["mensagem"] = "A leitura do log do SteamVR só está disponível no Windows."
        return resultado
    try:
        caminho = caminho_log_steamvr()
    except Exception:
        registar_log("ERRO AO PROCURAR O LOG DO STEAMVR\n" + traceback.format_exc())
        caminho = None
    if not caminho:
        resultado["mensagem"] = (
            "Não encontrei o log do SteamVR. Instala o SteamVR na Steam e abre-o uma vez; depois tenta outra vez."
        )
        return resultado
    try:
        texto = _ler_fim_ficheiro(caminho)
        linhas = [linha for linha in texto.splitlines() if linha.strip()]
        itens = analisar_log_steamvr(texto)
        modificado = datetime.fromtimestamp(caminho.stat().st_mtime).strftime("%d/%m/%Y %H:%M")
    except Exception:
        registar_log("ERRO AO LER O LOG DO STEAMVR\n" + traceback.format_exc())
        resultado["caminho"] = str(caminho)
        resultado["mensagem"] = "Não consegui ler o log do SteamVR. Fecha o SteamVR e tenta outra vez."
        return resultado
    resultado.update({
        "encontrado": True,
        "caminho": str(caminho),
        "ficheiro": caminho.name,
        "quando": modificado,
        "linhas": len(linhas),
        "itens": itens,
    })
    return resultado


def _item(grupo: str, titulo: str, estado: str, valor: str, dica: str = "") -> dict:
    return {"grupo": grupo, "titulo": titulo, "estado": estado, "valor": valor, "dica": dica}


def _verificar_linux() -> list[dict]:
    itens = [
        _item("Sistema", "Sistema operativo", "info",
              f"{platform.system()} {platform.release()} ({platform.machine()})",
              "A verificação completa só funciona no Windows 10 ou 11. No Windows, esta app testa o Steam, o SteamVR, os drivers e os dispositivos PSVR."),
    ]
    ram = _ram_gb()
    if ram:
        itens.append(_item("Sistema", "Memória RAM", "ok" if ram >= 8 else "aviso", f"{ram} GB",
                           "" if ram >= 8 else "O mínimo recomendado é 8 GB."))
    for titulo, dica in (
        ("Placa gráfica", "A verificação da placa gráfica só está disponível no Windows."),
        ("Steam e SteamVR", "A verificação do Steam só está disponível no Windows."),
        ("Drivers (iVRy / Trinus)", "A verificação dos drivers só está disponível no Windows."),
        ("App PlayStation VR2", "A verificação da app PSVR2 só está disponível no Windows."),
        ("Dispositivos PSVR ligados", "A verificação dos dispositivos só está disponível no Windows."),
        ("Dispositivos USB da Sony (caixa PSVR)", "A verificação dos dispositivos só está disponível no Windows."),
        ("Ecrãs ligados e PSVR como ecrã", "A verificação dos ecrãs só está disponível no Windows."),
        ("Saída de som", "A verificação do som só está disponível no Windows."),
        ("Bluetooth", "A verificação do Bluetooth só está disponível no Windows."),
    ):
        itens.append(_item("Sistema", titulo, "info", "Só disponível no Windows", dica))
    return itens


def _em_paralelo(tarefas: dict) -> dict:
    """Corre várias funções ao mesmo tempo (ex.: comandos PowerShell) e devolve os resultados."""
    resultados: dict = {}
    if not tarefas:
        return resultados
    with ThreadPoolExecutor(max_workers=min(10, len(tarefas)), thread_name_prefix="verificar") as executor:
        futuros = {nome: executor.submit(funcao) for nome, funcao in tarefas.items()}
        for nome, futuro in futuros.items():
            try:
                resultados[nome] = futuro.result()
            except Exception:
                resultados[nome] = None
    return resultados


def _sugestoes(itens: list[dict]) -> list[dict]:
    """Botões de ação para os problemas encontrados na verificação."""
    por_titulo = {it["titulo"]: it for it in itens}
    sugestoes: list[dict] = []

    def juntar(titulo: str, chave: str, rotulo: str) -> None:
        item = por_titulo.get(titulo)
        if item and item["estado"] in ("falha", "aviso"):
            if all(s["chave"] != chave for s in sugestoes):
                sugestoes.append({"chave": chave, "rotulo": rotulo})

    juntar("Steam", "steam-install", "Obter o Steam")
    juntar("SteamVR", "steamvr-store", "Instalar SteamVR")
    juntar("iVRy (driver PSVR)", "ivry-store", "iVRy PSVR (Steam)")
    juntar("iVRy (driver PSVR)", "trinus", "Trinus PSVR")
    juntar("PSVR detetado como ecrã", "display", "Definições de ecrã")
    return sugestoes


def _resumo_estados(itens: list[dict]) -> dict:
    resumo = {"ok": 0, "aviso": 0, "falha": 0, "info": 0}
    for it in itens:
        resumo[it["estado"]] = resumo.get(it["estado"], 0) + 1
    return resumo


def verificar_pc() -> dict:
    if os.name != "nt":
        itens = _verificar_linux()
        grupos: dict[str, list[dict]] = {}
        for it in itens:
            grupos.setdefault(it["grupo"], []).append(it)
        return {
            "plataforma": platform.system(),
            "windows": False,
            "itens": itens,
            "grupos": [{"nome": g, "itens": v} for g, v in grupos.items()],
            "resumo": _resumo_estados(itens),
            "sugestoes": [],
        }

    itens: list[dict] = []

    # Os comandos PowerShell são a parte lenta: correm todos ao mesmo tempo.
    dados = _em_paralelo({
        "cpu": lambda: correr_powershell("(Get-CimInstance Win32_Processor | Select-Object -First 1).Name"),
        "gpus": lambda: correr_powershell(
            '@(Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name) -join "|"'
        ),
        "ecras": _ecras_detalhe,
        "ecras_ativos": _ecras_ativos,
        "som_predefinido": _som_predefinido,
        "bt": lambda: correr_powershell(
            "Get-PnpDevice -Class Bluetooth -PresentOnly -ErrorAction SilentlyContinue | "
            "Select-Object -First 1 -ExpandProperty FriendlyName"
        ),
        "dispositivos": lambda: correr_powershell(
            "Get-PnpDevice -PresentOnly -ErrorAction SilentlyContinue | "
            "Where-Object { $_.FriendlyName -match 'PS ?VR|PlayStation.*(VR|Camera)|PS4 Camera|PS Move|VirtualLink' } | "
            "ForEach-Object { ($_.Status.ToString() + ': ' + $_.FriendlyName) }"
        ),
        "sony": lambda: correr_powershell(
            "Get-PnpDevice -PresentOnly -ErrorAction SilentlyContinue | "
            "Where-Object { $_.InstanceId -match 'VID_054C' } | "
            "ForEach-Object { ($_.Status.ToString() + ': ' + $_.FriendlyName) }"
        ),
        "som": lambda: correr_powershell(
            "Get-CimInstance Win32_SoundDevice -ErrorAction SilentlyContinue | ForEach-Object { $_.Name }"
        ),
    })
    cpu = str(dados.get("cpu") or "")
    gpus_raw = str(dados.get("gpus") or "")
    ecras = dados.get("ecras") or []
    bt = str(dados.get("bt") or "")
    saida = str(dados.get("dispositivos") or "")
    saida_sony = str(dados.get("sony") or "")
    som = str(dados.get("som") or "")
    ecras_ativos = dados.get("ecras_ativos") or []
    if not isinstance(ecras_ativos, list):
        ecras_ativos = []
    modo_ecras = _modo_ecras(ecras_ativos)
    som_predefinido = str(dados.get("som_predefinido") or "")

    # --- Sistema -----------------------------------------------------------
    build = 0
    try:
        build = int(sys.getwindowsversion().build)  # type: ignore[attr-defined]
    except Exception:
        pass
    nome_win = "Windows 11" if build >= 22000 else ("Windows 10" if build >= 10240 else "Windows")
    itens.append(_item(
        "Sistema", "Sistema operativo", "ok" if build >= 10240 else "aviso",
        f"{nome_win} (build {build}, {platform.machine()})",
        "" if build >= 10240 else "É necessário Windows 10 ou 11 de 64 bits.",
    ))

    itens.append(_item("Sistema", "Processador", "ok" if cpu else "info", cpu or "Não foi possível ler",
                       "Mínimo para PSVR2: Intel Core i5-7600 ou AMD Ryzen 3 3100 (Zen 2 ou mais recente)."))

    ram = _ram_gb()
    if ram is None:
        itens.append(_item("Sistema", "Memória RAM", "info", "Não foi possível ler"))
    else:
        itens.append(_item("Sistema", "Memória RAM", "ok" if ram >= 8 else "aviso", f"{ram} GB",
                           "" if ram >= 8 else "O mínimo para PSVR2 é 8 GB."))

    gpus = [g.strip() for g in gpus_raw.split("|") if g.strip()] if gpus_raw else []
    if not gpus:
        itens.append(_item("Sistema", "Placa gráfica", "info", "Não foi possível ler"))
    else:
        basica = all("Microsoft Basic" in g for g in gpus)
        if basica:
            estado, dica = "falha", "Instala o driver da placa gráfica (NVIDIA/AMD). Sem ele o SteamVR não funciona."
        elif any(k in " ".join(gpus).lower() for k in ("nvidia", "geforce", "rtx", "gtx", "radeon", "amd", "arc")):
            estado, dica = "ok", "Mínimo para PSVR2: GTX 1650 ou RX 5500 XT (ou melhor). Para PSVR original basta uma saída HDMI na placa."
        else:
            estado, dica = "aviso", "Pode ser uma placa integrada. Para PSVR2 é precisa uma placa dedicada (GTX 1650 / RX 5500 XT ou melhor)."
        itens.append(_item("Sistema", "Placa gráfica", estado, " / ".join(gpus), dica))

    if not isinstance(ecras, list):
        ecras = []
    psvr_ecra = False
    if ecras:
        nomes_ecras = []
        for fabricante, nome in ecras:
            rotulo = nome or "Ecrã sem nome"
            if fabricante and fabricante.upper() not in rotulo.upper():
                rotulo = f"{rotulo} ({fabricante})"
            nomes_ecras.append(rotulo)
        itens.append(_item(
            "Sistema", "Ecrãs ligados", "info", f"{len(ecras)}: " + "; ".join(nomes_ecras),
            "O PSVR original aparece no Windows como um ecrã 1920×1080 (nas placas NVIDIA pode chamar-se «SIE HMD»).",
        ))
        texto_ecras = " ".join(f"{f} {n}" for f, n in ecras).lower()
        psvr_ecra = any(k in texto_ecras for k in ("psvr", "ps vr", "sie hmd", "playstation", "sony", "sny"))
        if psvr_ecra and modo_ecras:
            ecra_psvr = _psvr_entre_ecras_ativos(ecras_ativos)
            if ecra_psvr is None and len(ecras_ativos) == 1:
                ecra_psvr = ecras_ativos[0]
            resolucao_psvr = f"{ecra_psvr['largura']}×{ecra_psvr['altura']}" if ecra_psvr else ""
            valor_psvr = "Sim" + (f" — {resolucao_psvr}" if resolucao_psvr else "")
            valor_psvr += f" em «{modo_ecras}»" if modo_ecras != "Só um ecrã ativo" else " (só um ecrã ativo)"
            resolucao_ok = resolucao_psvr in ("", "1920×1080")
            if modo_ecras == "Estender" and resolucao_ok:
                estado_psvr = "ok"
                dica_psvr = "O PSVR está em «Estender»" + (f" a {resolucao_psvr}" if resolucao_psvr else "") + ". O monitor normal deve ser o principal."
            elif modo_ecras == "Duplicar":
                estado_psvr = "aviso"
                dica_psvr = "O PSVR está em «Duplicar»: os dois ecrãs mostram a mesma imagem. Nas definições de ecrã, escolhe «Estender» e deixa o monitor como principal."
            elif modo_ecras == "Só um ecrã ativo":
                estado_psvr = "aviso"
                dica_psvr = "O Windows só tem um ecrã ativo. O PSVR deve aparecer como segundo ecrã: nas definições de ecrã, escolhe «Estender» e deixa o monitor como principal."
            else:
                estado_psvr = "aviso"
                dica_psvr = f"O ecrã do PSVR está a {resolucao_psvr}. Nas definições de ecrã, escolhe 1920×1080 e «Estender»."
        else:
            estado_psvr = "ok" if psvr_ecra else "aviso"
            valor_psvr = "Sim" if psvr_ecra else "Não encontrei nenhum ecrã com nome Sony/PSVR"
            dica_psvr = "" if psvr_ecra else "Liga o HDMI da caixa de processamento (entrada «HDMI PS4») à saída HDMI da placa gráfica, o visor à caixa e a caixa à corrente. O PSVR deve aparecer como um segundo ecrã, em «Estender»."
        itens.append(_item("Sistema", "PSVR detetado como ecrã", estado_psvr, valor_psvr, dica_psvr))
    else:
        monitores = _contar_monitores()
        if monitores:
            itens.append(_item(
                "Sistema", "Ecrãs ligados neste momento", "info", str(monitores),
                "Para o PSVR original: o visor deve aparecer como segundo ecrã, em «Estender». O monitor principal não deve ser o PSVR.",
            ))

    if ecras_ativos:
        estado_modo = "info"
        dica_modo = "O PSVR original deve aparecer como segundo ecrã, em «Estender», a 1920×1080. O monitor normal deve ser o principal."
        if psvr_ecra:
            if modo_ecras == "Estender":
                estado_modo = "ok"
                dica_modo = "O PSVR está em «Estender». Confirma que o monitor normal é o principal e que o ecrã do PSVR está a 1920×1080."
            elif modo_ecras == "Duplicar":
                estado_modo = "aviso"
                dica_modo = "O PSVR está em «Duplicar»: o visor mostra a mesma imagem do monitor. Nas definições de ecrã, escolhe «Estender»."
            elif modo_ecras == "Só um ecrã ativo":
                estado_modo = "aviso"
                dica_modo = "Só há um ecrã ativo. Liga o PSVR e escolhe «Estender» nas definições de ecrã."
        itens.append(_item(
            "Sistema", "Modo dos ecrãs (Estender/Duplicar)", estado_modo,
            f"{modo_ecras} — {len(ecras_ativos)} ecrã(s): {_descrever_ecras(ecras_ativos)}",
            dica_modo,
        ))

    itens.append(_item(
        "Sistema", "Bluetooth", "ok" if bt else "aviso",
        bt or "Não encontrei adaptador Bluetooth",
        "Necessário para os controladores Sense do PSVR2 (Bluetooth 4.0 ou mais recente). Não é necessário para o PSVR original.",
    ))

    # --- Steam, SteamVR, drivers e apps ----------------------------------
    steam = caminho_steam()
    itens.append(_item("Steam e apps", "Steam", "ok" if steam else "falha",
                       str(steam) if steam else "Não encontrado",
                       "" if steam else "Instala o Steam em https://store.steampowered.com/about/"))

    steamvr = encontrar_app_steam(250820, ("SteamVR",))
    itens.append(_item("Steam e apps", "SteamVR", "ok" if steamvr else "falha",
                       "Instalado" if steamvr else "Não encontrado",
                       "" if steamvr else "Instala o SteamVR na Steam (app gratuita)."))

    drivers = drivers_openvr()
    tem_ivry_driver = any("ivry" in d.lower() for d in drivers)
    tem_trinus_driver = any("trinus" in d.lower() for d in drivers)

    pastas_ivry: list[str] = []
    pastas_trinus: list[str] = []
    for lib in bibliotecas_steam():
        comum = lib / "steamapps" / "common"
        if comum.exists():
            try:
                for filho in comum.iterdir():
                    nome = filho.name.lower()
                    if nome.startswith("ivry"):
                        pastas_ivry.append(filho.name)
                    if nome.startswith("trinus"):
                        pastas_trinus.append(filho.name)
            except Exception:
                pass
    ivry_premium = app_instalado_steam(1005971) or tem_ivry_driver
    ivry_base = app_instalado_steam(992490) or bool(pastas_ivry)
    ivry_instalado = ivry_premium or ivry_base
    if ivry_premium:
        ivry_valor = "Instalado (iVRy PSVR Premium)"
    elif ivry_base:
        ivry_valor = "Instalado (iVRy PSVR Lite / base)"
    else:
        ivry_valor = "Não encontrado"
    itens.append(_item(
        "Steam e apps", "iVRy (driver PSVR)", "ok" if ivry_instalado else "aviso", ivry_valor,
        "" if ivry_instalado else "Necessário para o PSVR original (ou usa o Trinus PSVR).",
    ))

    trinus_instalado = tem_trinus_driver or bool(pastas_trinus)
    if not trinus_instalado:
        for base in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles")):
            if base and (Path(base) / "Trinus PSVR").exists():
                trinus_instalado = True
                break
    itens.append(_item(
        "Steam e apps", "Trinus PSVR (alternativa)", "ok" if trinus_instalado else "info",
        "Instalado" if trinus_instalado else "Não encontrado",
        "" if trinus_instalado else "Alternativa ao iVRy para o PSVR original. Opcional.",
    ))

    psvr2_app = encontrar_app_steam(2580190, ("PlayStation VR2 App", "PlayStation VR2"))
    itens.append(_item(
        "Steam e apps", "App PlayStation VR2", "ok" if psvr2_app else "info",
        "Instalada" if psvr2_app else "Não encontrada",
        "" if psvr2_app else "Necessária para o PSVR2. É gratuita na Steam.",
    ))

    # --- Dispositivos -----------------------------------------------------
    dispositivos = [linha.strip() for linha in saida.splitlines() if linha.strip()]
    dispositivos = sorted(set(dispositivos))[:8]
    itens.append(_item(
        "Dispositivos", "Dispositivos PlayStation VR ligados", "ok" if dispositivos else "aviso",
        " | ".join(dispositivos) if dispositivos else "Nenhum encontrado",
        "" if dispositivos else "Liga a caixa de processamento (PSVR) ou o adaptador (PSVR2) por USB e volta a verificar. Isto é normal se ainda não estiveres a usá-los.",
    ))

    sony = sorted(set(linha.strip() for linha in saida_sony.splitlines() if linha.strip()))[:8]
    itens.append(_item(
        "Dispositivos", "Dispositivos USB da Sony (caixa PSVR)", "ok" if sony else "info",
        " | ".join(sony) if sony else "Nenhum encontrado",
        "A caixa de processamento do PSVR é um dispositivo USB da Sony. Um comando DualShock 4 também pode aparecer: ignora. Se não vês a caixa, liga o cabo USB da caixa diretamente a uma porta USB do PC (sem hub).",
    ))

    dispositivos_som = [linha.strip() for linha in som.splitlines() if linha.strip()][:6]
    lista_som = " | ".join(dispositivos_som) if dispositivos_som else "Não foi possível ler"
    if som_predefinido:
        som_psvr = _som_parece_psvr(som_predefinido)
        if som_psvr:
            estado_som = "ok"
            dica_som = "A saída predefinida parece ser a caixa do PSVR. O som deve sair pelos fones do visor."
        else:
            estado_som = "aviso" if psvr_ecra else "info"
            dica_som = (
                f"A saída predefinida é «{som_predefinido}». Para ouvires nos fones do visor, escolhe nas definições "
                "de som do Windows o dispositivo de saída USB da caixa de processamento (pode chamar-se "
                "«USB Audio Device» ou «PSVR»)."
            )
        itens.append(_item(
            "Dispositivos", "Saída de som", estado_som,
            f"Predefinida: {som_predefinido} | Dispositivos: {lista_som}",
            dica_som,
        ))
    else:
        itens.append(_item(
            "Dispositivos", "Saída de som", "info", lista_som,
            "Para ouvires nos fones do visor, escolhe nas definições de som do Windows o dispositivo de saída USB da caixa de processamento (pode chamar-se «USB Audio Device» ou «PSVR»).",
        ))

    grupos: dict[str, list[dict]] = {}
    for it in itens:
        grupos.setdefault(it["grupo"], []).append(it)
    return {
        "plataforma": "Windows",
        "windows": True,
        "itens": itens,
        "grupos": [{"nome": g, "itens": v} for g, v in grupos.items()],
        "resumo": _resumo_estados(itens),
        "sugestoes": _sugestoes(itens),
    }


# ---------------------------------------------------------------------------
# Servidor local
# ---------------------------------------------------------------------------

TIPOS = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".ico": "image/x-icon",
}


class Handler(BaseHTTPRequestHandler):
    server_version = "PSVRnoPC/" + VERSAO

    def log_message(self, formato, *args):  # silencia o registo no terminal
        return

    def _json(self, codigo: int, dados: dict) -> None:
        corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def _estatico(self, caminho_rel: str) -> None:
        base = pasta_web().resolve()
        alvo = (base / caminho_rel).resolve()
        if base != alvo and base not in alvo.parents:
            self.send_error(403)
            return
        if not alvo.is_file():
            self.send_error(404)
            return
        try:
            corpo = alvo.read_bytes()
        except Exception:
            self.send_error(500)
            return
        self.send_response(200)
        self.send_header("Content-Type", TIPOS.get(alvo.suffix.lower(), "application/octet-stream"))
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(corpo)

    def _ler_json(self) -> dict:
        try:
            tamanho = int(self.headers.get("Content-Length") or 0)
            if tamanho <= 0 or tamanho > 1_000_000:
                return {}
            dados = json.loads(self.rfile.read(tamanho).decode("utf-8"))
            return dados if isinstance(dados, dict) else {}
        except Exception:
            return {}

    def do_GET(self):
        caminho = urlparse(self.path).path
        if caminho in ("/", "/index.html"):
            self._estatico("index.html")
        elif caminho == "/api/estado":
            self._json(200, ler_estado())
        elif caminho == "/api/verificar":
            try:
                self._json(200, verificar_pc())
            except Exception:
                registar_log("ERRO NA VERIFICAÇÃO DO PC\n" + traceback.format_exc())
                self._json(500, {"erro": "Não foi possível concluir a verificação. Detalhes em " + str(ficheiro_log())})
        elif caminho == "/api/info":
            self._json(200, {"app": APP_NOME, "versao": VERSAO, "acoes": sorted(list(ACOES) + list(ACOES_PASTA) + list(ACOES_ESPECIAIS))})
        elif caminho == "/api/atualizacao":
            self._json(200, consultar_atualizacao())
        elif caminho == "/api/steamvr-log":
            try:
                self._json(200, ler_log_steamvr())
            except Exception:
                registar_log("ERRO AO LER O LOG DO STEAMVR\n" + traceback.format_exc())
                self._json(500, {"erro": "Não foi possível ler o log do SteamVR. Detalhes em " + str(ficheiro_log())})
        elif caminho.startswith("/api/"):
            self._json(404, {"erro": "Rota desconhecida."})
        else:
            self._estatico(caminho.lstrip("/"))

    def do_POST(self):
        caminho = urlparse(self.path).path
        dados = self._ler_json()
        if caminho == "/api/estado":
            try:
                self._json(200, guardar_estado(dados))
            except Exception:
                self._json(500, {"erro": "Não foi possível guardar o progresso."})
        elif caminho == "/api/abrir":
            if not self.headers.get("X-PSVR-No-PC"):
                self._json(403, {"erro": "Pedido inválido."})
                return
            chave = str(dados.get("chave", ""))
            ok, mensagem = abrir_chave(chave)
            self._json(200 if ok else 400, {"ok": ok, "mensagem": mensagem})
        elif caminho == "/api/atualizar":
            if not self.headers.get("X-PSVR-No-PC"):
                self._json(403, {"erro": "Pedido inválido."})
                return
            try:
                resultado = instalar_atualizacao(self.server)
            except Exception:
                registar_log("ERRO NA ATUALIZAÇÃO\n" + traceback.format_exc())
                self._json(500, {"erro": "Não foi possível atualizar a app. Detalhes em " + str(ficheiro_log())})
                return
            self._json(200, resultado)
        else:
            self._json(404, {"erro": "Rota desconhecida."})


# ---------------------------------------------------------------------------
# Arranque
# ---------------------------------------------------------------------------

def escolher_porta(preferida: int, anfitriao: str = "127.0.0.1") -> int:
    import socket
    for porta in range(preferida, preferida + 25):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind((anfitriao, porta))
                return porta
            except OSError:
                continue
    raise RuntimeError("Não há portas livres para iniciar a app.")


def abrir_janela(url: str) -> None:
    if os.name == "nt":
        candidatos = [
            os.environ.get("ProgramFiles(x86)", "") + r"\Microsoft\Edge\Application\msedge.exe",
            os.environ.get("ProgramFiles", "") + r"\Microsoft\Edge\Application\msedge.exe",
            os.environ.get("ProgramFiles", "") + r"\Google\Chrome\Application\chrome.exe",
            os.environ.get("ProgramFiles(x86)", "") + r"\Google\Chrome\Application\chrome.exe",
            os.environ.get("LOCALAPPDATA", "") + r"\Google\Chrome\Application\chrome.exe",
        ]
        for exe in candidatos:
            if exe and Path(exe).exists():
                try:
                    subprocess.Popen([exe, f"--app={url}", "--window-size=1200,800"])
                    return
                except Exception:
                    pass
    webbrowser.open(url)


def _dizer(texto: str) -> None:
    """Escreve no terminal quando ele existe (com --windowed não existe)."""
    if sys.stdout:
        try:
            print(texto)
        except Exception:
            pass


class Servidor(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):
        registar_log("ERRO AO TRATAR UM PEDIDO\n" + traceback.format_exc())


def _erro_nao_apanhado(tipo, valor, tb) -> None:
    if issubclass(tipo, KeyboardInterrupt):
        return
    texto = "".join(traceback.format_exception(tipo, valor, tb))
    registar_log("ERRO NÃO APANHADO\n" + texto)
    avisar_erro_fatal(
        "A app encontrou um erro inesperado e vai fechar.\n\nDetalhes em:\n" + str(ficheiro_log())
    )


def _erro_thread(args) -> None:
    if args.exc_type is SystemExit:
        return
    nome = args.thread.name if args.thread else "?"
    texto = "".join(traceback.format_exception(args.exc_type, args.exc_value, args.exc_traceback))
    registar_log(f"ERRO NUMA TAREFA EM SEGUNDO PLANO ({nome})\n" + texto)


def _executar(args) -> int:
    congelado = "sim" if getattr(sys, "frozen", False) else "não"
    registar_log(
        f"Arranque: {APP_NOME} {VERSAO} | Python {platform.python_version()} | "
        f"{platform.platform()} | congelado={congelado}"
    )

    if args.verificar:
        _dizer(json.dumps(verificar_pc(), ensure_ascii=False, indent=2))
        return 0

    porta = escolher_porta(args.port, args.host)
    url = f"http://127.0.0.1:{porta}/"
    servidor = Servidor((args.host, porta), Handler)

    _dizer(f"{APP_NOME} {VERSAO}")
    _dizer(f"A correr em {url}")
    _dizer("Fecha esta janela (ou CTRL+C) para parar a app.")
    if getattr(sys, "frozen", False):
        _dizer(f"Registo de erros: {ficheiro_log()}")
    registar_log(f"Servidor pronto em {url}")

    if not args.no_browser:
        threading.Timer(0.4, abrir_janela, args=(url,)).start()

    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        _dizer("\nA app foi fechada.")
        registar_log("App fechada pelo utilizador (CTRL+C).")
    finally:
        servidor.server_close()
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=APP_NOME)
    parser.add_argument("--port", type=int, default=PORTA_BASE, help="Porta local (predefinição: 8765)")
    parser.add_argument("--host", default="127.0.0.1", help="Endereço de escuta (predefinição: 127.0.0.1, só este PC)")
    parser.add_argument("--no-browser", action="store_true", help="Não abrir a janela automaticamente")
    parser.add_argument("--verificar", action="store_true", help="Só verificar o PC e mostrar o resultado")
    args = parser.parse_args()

    sys.excepthook = _erro_nao_apanhado
    threading.excepthook = _erro_thread

    try:
        return _executar(args)
    except SystemExit:
        raise
    except Exception:
        texto = traceback.format_exc()
        registar_log("ERRO FATAL NO ARRANQUE\n" + texto)
        avisar_erro_fatal(
            "O PSVR no PC não conseguiu arrancar.\n\nDetalhes em:\n" + str(ficheiro_log())
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())
