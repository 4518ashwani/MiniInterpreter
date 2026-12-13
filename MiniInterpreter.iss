
#define MyAppName "Mini Interpreter"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Compiler Design Project"

[Setup]
AppId={{A81C7E25-4D91-4D8B-9E51-7B3F4D2A610C}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\Programs\MiniInterpreter
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=installer
OutputBaseFilename=MiniInterpreter_Setup
SetupIconFile=MiniInterpreter.ico
UninstallDisplayIcon={app}\MiniInterpreter.exe
Compression=lzma
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "dist\MiniInterpreter.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Mini Interpreter"; Filename: "{app}\MiniInterpreter.exe"
Name: "{autodesktop}\Mini Interpreter"; Filename: "{app}\MiniInterpreter.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\MiniInterpreter.exe"; Description: "Launch Mini Interpreter"; Flags: postinstall nowait skipifsilent
