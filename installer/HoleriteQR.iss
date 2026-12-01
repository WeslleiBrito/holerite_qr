#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif
#define AppName "Holerite QR"
#define AppExe "HoleriteQR.exe"

[Setup]
AppId={{8F3C2A71-5B4E-4D9A-9C1E-HOLERITEQR01}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=Wesllei
DefaultDirName={autopf}\HoleriteQR
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=..\dist
OutputBaseFilename=HoleriteQR-Setup-{#AppVersion}
SetupIconFile=..\holerite_qr\ui\assets\icon.ico
UninstallDisplayIcon={app}\{#AppExe}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=yes

[Languages]
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktop"; Description: "Criar atalho na Área de Trabalho"; GroupDescription: "Atalhos:"

[Dirs]
Name: "{userappdata}\HoleriteQR"

[Files]
Source: "..\dist\HoleriteQR\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{group}\Pasta de dados (banco)"; Filename: "{userappdata}\HoleriteQR"
Name: "{group}\Desinstalar {#AppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktop

[Run]
Filename: "{app}\{#AppExe}"; Description: "Abrir {#AppName}"; Flags: nowait postinstall skipifsilent
