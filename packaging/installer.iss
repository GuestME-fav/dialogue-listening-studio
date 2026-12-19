#ifndef StudioVersion
  #error "Run packaging/build_windows.ps1 to supply the application version."
#endif
#ifndef StudioDistDir
  #error "Run packaging/build_windows.ps1 to supply the path to the portable build."
#endif
#ifndef StudioRetiredFiles
  #error "Run packaging/build_windows.ps1 to supply the retirement manifest."
#endif
#ifndef StudioSystemCrt
  #error "Run packaging/build_windows.ps1 to supply the system CRT list."
#endif
#ifndef StudioAppName
  #error "Run packaging/build_windows.ps1 to supply the application display name."
#endif
#define StudioAppId "KokoroListeningStudio.Desktop"

[Setup]
AppId={#StudioAppId}
AppName={#StudioAppName}
AppVersion={#StudioVersion}
DefaultDirName={localappdata}\Programs\KokoroListeningStudio
DefaultGroupName={#StudioAppName}
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\release
OutputBaseFilename=KokoroListeningStudio-Setup
Compression=lzma2
SolidCompression=yes
SetupIconFile=..\src\kokoro_studio\assets\studio.ico
WizardSmallImageFile=..\src\kokoro_studio\assets\studio.png
UninstallDisplayIcon={app}\KokoroListeningStudio.exe
[Files]
Source: "{#StudioRetiredFiles}"; Flags: dontcopy noencryption
Source: "{#StudioDistDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\{#StudioAppName}"; Filename: "{app}\KokoroListeningStudio.exe"
Name: "{userdesktop}\{#StudioAppName}"; Filename: "{app}\KokoroListeningStudio.exe"; Tasks: desktopicon
[Tasks]
Name: desktopicon; Description: "Create a desktop shortcut"; Flags: unchecked
[Run]
Filename: "{app}\KokoroListeningStudio.exe"; Description: "Launch {#StudioAppName}"; Flags: nowait postinstall skipifsilent

[Code]
const
  StudioUninstallKey = 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{#StudioAppId}_is1';
  InvalidFileAttributes = $FFFFFFFF;
  DirectoryAttribute = $10;
  ReparsePointAttribute = $400;
  RetiredManifestName = 'retired-files.txt';
  SystemCrt = '{#StudioSystemCrt}';
  VisualCppDownload = 'https://aka.ms/vc14/vc_redist.x64.exe';
  VisualCppInstructions =
    '{#StudioAppName} requires Microsoft Visual C++ v14 Redistributable (x64). ' +
    'Install the runtime from Microsoft, then run Setup again.';

var
  UpgradeDir: String;

function GetWindowsFileAttributes(const FileName: String): Cardinal;
  external 'GetFileAttributesW@kernel32.dll stdcall';

function InitializeSetup: Boolean;
var
  DllNames: TStringList;
  RuntimeDll, SystemDir: String;
  ErrorCode, Index: Integer;
begin
  { The 64-bit install mode makes this check use the native system directory. }
  SystemDir := AddBackslash(ExpandConstant('{sys}'));
  Result := True;
  DllNames := TStringList.Create;
  try
    DllNames.CommaText := SystemCrt;
    for Index := 0 to DllNames.Count - 1 do
    begin
      RuntimeDll := SystemDir + DllNames[Index];
      if not FileExists(RuntimeDll) then
      begin
        Result := False;
        Log('Required Visual C++ x64 runtime DLL missing: ' + RuntimeDll);
      end;
    end;
  finally
    DllNames.Free;
  end;

  if Result then
  begin
    Log('Found required Visual C++ x64 runtime DLLs in: ' + SystemDir);
    Exit;
  end;

  Log(VisualCppInstructions + ' ' + VisualCppDownload);
  if WizardSilent then
    Exit;

  if MsgBox(VisualCppInstructions + #13#10#13#10 +
      'Open the official Microsoft download?', mbConfirmation,
      MB_YESNO or MB_DEFBUTTON2) = IDYES then
    if not ShellExec('open', VisualCppDownload, '', '', SW_SHOWNORMAL,
        ewNoWait, ErrorCode) then
    begin
      Log('Could not open the Microsoft download. Error code: ' + IntToStr(ErrorCode));
      MsgBox(VisualCppInstructions + #13#10 + VisualCppDownload, mbInformation, MB_OK);
    end;
end;

function RegisteredUpgradeDir: String;
var
  PreviousDir, TargetDir: String;
begin
  Result := '';
  if not RegQueryStringValue(HKCU, StudioUninstallKey, 'InstallLocation', PreviousDir) then
    Exit;
  if not PathIsRooted(PreviousDir) then
    Exit;
  TargetDir := ExpandFileName(ExpandConstant('{app}'));
  if PathSame(RemoveBackslashUnlessRoot(ExpandFileName(PreviousDir)),
      RemoveBackslashUnlessRoot(TargetDir)) and
      FileExists(AddBackslash(TargetDir) + 'KokoroListeningStudio.exe') then
    Result := TargetDir;
end;

function IsPlainFile(const FileName: String): Boolean;
var
  Attributes: Cardinal;
  Folder, Parent: String;
begin
  Result := False;
  Attributes := GetWindowsFileAttributes(FileName);
  if (Attributes = InvalidFileAttributes) or
      ((Attributes and (DirectoryAttribute or ReparsePointAttribute)) <> 0) then
    Exit;

  { Reject directory links as well as file links before hashing or deleting. }
  Folder := ExtractFileDir(FileName);
  while Folder <> '' do
  begin
    Attributes := GetWindowsFileAttributes(Folder);
    if (Attributes = InvalidFileAttributes) or
        ((Attributes and ReparsePointAttribute) <> 0) then
      Exit;
    Parent := ExtractFileDir(Folder);
    if PathSame(Parent, Folder) then
      Break;
    Folder := Parent;
  end;
  Result := True;
end;

procedure RemoveRetiredFiles(const InstallDir: String);
var
  Lines: TArrayOfString;
  Index, Removed: Integer;
  Line, InternalPrefix, RelativeName, FileName: String;
begin
  try
    ExtractTemporaryFile(RetiredManifestName);
    if not LoadStringsFromFile(ExpandConstant('{tmp}\') + RetiredManifestName, Lines) then
      Exit;
  except
    Log('Could not load retired-file list: ' + GetExceptionMessage);
    Exit;
  end;

  InternalPrefix := AddBackslash(InstallDir) + '_internal\';
  Removed := 0;
  for Index := 0 to GetArrayLength(Lines) - 1 do
  begin
    Line := Lines[Index];
    if Pos(' ', Line) <> 65 then
      Continue;
    RelativeName := Copy(Line, 66, Length(Line));
    if PathIsRooted(RelativeName) or PathHasInvalidCharacters(RelativeName, False) then
      Continue;
    FileName := ExpandFileName(AddBackslash(InstallDir) + RelativeName);
    if not PathStartsWith(FileName, InternalPrefix, True) then
      Continue;
    if not IsPlainFile(FileName) then
      Continue;
    try
      if CompareText(GetSHA256OfFile(FileName), Copy(Line, 1, 64)) = 0 then
      begin
        if DeleteFile(FileName) then
          Removed := Removed + 1
        else
          Log('Could not remove retired file: ' + RelativeName);
      end;
    except
      Log('Could not verify retired file ' + RelativeName + ': ' + GetExceptionMessage);
    end;
  end;
  Log(Format('Removed %d retired files from the prior installation.', [Removed]));
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssInstall then
    UpgradeDir := RegisteredUpgradeDir
  else if (CurStep = ssPostInstall) and (UpgradeDir <> '') then
    RemoveRetiredFiles(UpgradeDir);
end;
