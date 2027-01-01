; Instalador do Ouvido (Inno Setup). Instala só para o usuário atual, sem pedir administrador.
[Setup]
AppId=ouvido-maria-brito15
AppName=Ouvido
AppVersion={#Versao}
AppPublisher=Duda P. Brito
DefaultDirName={localappdata}\Programs\Ouvido
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
DisableProgramGroupPage=yes
OutputDir=..\saida
OutputBaseFilename=Ouvido-Instalar
SetupIconFile=..\recursos\ouvido.ico
UninstallDisplayIcon={app}\Ouvido.exe
CloseApplications=yes
WizardStyle=modern

[Languages]
Name: "pt"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "atalho"; Description: "Criar atalho na área de trabalho"
Name: "iniciar"; Description: "Iniciar com o Windows, em segundo plano"; Flags: unchecked

[Files]
Source: "..\dist\Ouvido\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{userprograms}\Ouvido"; Filename: "{app}\Ouvido.exe"
Name: "{userdesktop}\Ouvido"; Filename: "{app}\Ouvido.exe"; Tasks: atalho

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "Ouvido"; ValueData: """{app}\Ouvido.exe"" --segundo-plano"; Flags: uninsdeletevalue; Tasks: iniciar

[Run]
Filename: "{app}\Ouvido.exe"; Description: "Abrir o Ouvido"; Flags: nowait postinstall skipifsilent
