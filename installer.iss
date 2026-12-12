; Скрипт установщика Ace Fox для Inno Setup 6
; Сборка: ISCC.exe installer.iss

#define MyAppName "Ace Fox"
#define MyAppVersion "1.1p"
#define MyAppPublisher "arvenik"
#define MyAppExeName "Ace Fox.exe"

[Setup]
AppId={{35C279BC-30C0-4928-8C75-81ABF780498B}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL=https://github.com/arvenik/brawser-ace-fox-
AppSupportURL=https://github.com/arvenik/brawser-ace-fox-/issues
AppUpdatesURL=https://github.com/arvenik/brawser-ace-fox-/releases
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=dist_installer
OutputBaseFilename=AceFox-Setup-{#MyAppVersion}
SetupIconFile=C:\Users\User\Desktop\nokia\fox.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
VersionInfoVersion=1.1.0.0
VersionInfoCompany={#MyAppPublisher}
VersionInfoDescription=Установщик {#MyAppName} {#MyAppVersion}
VersionInfoProductName={#MyAppName}
VersionInfoProductVersion=1.1.0.0
MinVersion=10.0

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "C:\\Users\\User\\Desktop\\nokia\\dist\\Ace Fox.exe"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"
