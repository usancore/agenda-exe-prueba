[Setup]
AppName=FocusRabbit
AppVersion=1.0.0
AppPublisher=Teite Studio Interactive
AppPublisherURL=https://github.com/
DefaultDirName={autopf}\FocusRabbit
DefaultGroupName=FocusRabbit
AllowNoIcons=yes
OutputDir=Output
OutputBaseFilename=FocusRabbit_Setup
SetupIconFile=icono.ico
Compression=lzma
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\main\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\FocusRabbit"; Filename: "{app}\main.exe"; IconFilename: "{app}\icono.ico"
Name: "{autodesktop}\FocusRabbit"; Filename: "{app}\main.exe"; IconFilename: "{app}\icono.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\main.exe"; Description: "{cm:LaunchProgram,FocusRabbit}"; Flags: nowait postinstall skipifsilent
