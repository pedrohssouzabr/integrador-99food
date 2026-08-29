[Setup]
AppName=Integrador 99Food
AppVersion=1.2.0
DefaultDirName=C:\GOURMET\INTEGRADOR99FOOD
DefaultGroupName=Integrador 99Food
OutputDir=Output
OutputBaseFilename=Instalador_Integrador99Food_v1.2.0
Compression=lzma
SolidCompression=yes
DisableProgramGroupPage=yes
ArchitecturesInstallIn64BitMode=x64

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Files]
Source: "..\dist\Integrador99food.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\scripts\*.sql"; DestDir: "{app}\scripts"; Flags: ignoreversion
Source: "..\config\credenciais_99food.ini"; DestDir: "{app}\config"; Flags: ignoreversion

[Icons]
Name: "{group}\Integrador 99Food"; Filename: "{app}\Integrador99food.exe"
Name: "{group}\Desinstalar Integrador 99Food"; Filename: "{uninstallexe}"
Name: "{commondesktop}\Integrador 99Food"; Filename: "{app}\Integrador99food.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Criar atalho na área de trabalho"; GroupDescription: "Atalhos adicionais:"

[Run]
Filename: "{app}\Integrador99food.exe"; Description: "Abrir o Integrador 99Food agora"; Flags: nowait postinstall skipifsilent