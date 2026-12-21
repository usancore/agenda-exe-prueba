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
Source: "dist\FocusRabbit.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\FocusRabbit"; Filename: "{app}\FocusRabbit.exe"; IconFilename: "{app}\FocusRabbit.exe"
Name: "{autodesktop}\FocusRabbit"; Filename: "{app}\FocusRabbit.exe"; IconFilename: "{app}\FocusRabbit.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\FocusRabbit.exe"; Description: "{cm:LaunchProgram,FocusRabbit}"; Flags: nowait postinstall skipifsilent
