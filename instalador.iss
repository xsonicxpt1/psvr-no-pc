; Instalador do PSVR no PC (Inno Setup 6)
#define MyAppName "PSVR no PC"
#define MyAppVersion "1.10.0"
#define MyAppExeName "PSVR no PC.exe"

[Setup]
AppId={{8E4B5B45-3B7C-4C7E-9B7E-6C1F2C0A1D11}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher=PSVR no PC
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
RestartApplications=no
OutputDir=instalador
OutputBaseFilename=PSVR-no-PC-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\{#MyAppExeName}

[Languages]
Name: "portuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "Criar atalho no Ambiente de Trabalho"; GroupDescription: "Atalhos:"

[Files]
Source: "dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Abrir o {#MyAppName}"; Flags: nowait postinstall skipifsilent
Filename: "{app}\{#MyAppExeName}"; Flags: nowait; Check: WizardSilent
