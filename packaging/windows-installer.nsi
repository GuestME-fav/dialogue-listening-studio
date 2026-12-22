Unicode True
!include "MUI2.nsh"
!include "x64.nsh"

Name "Dialogue Listening Studio ${DLS_VERSION}"
OutFile "${DLS_SETUP}"
InstallDir "$LOCALAPPDATA\Programs\DialogueListeningStudio-${DLS_VERSION}"
RequestExecutionLevel user
SetCompressor zlib
Icon "${DLS_ICON}"
UninstallIcon "${DLS_ICON}"

!define REG_KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\DialogueListeningStudio-${DLS_VERSION}"
!define SHORTCUT "$SMPROGRAMS\Dialogue Listening Studio ${DLS_VERSION}.lnk"
!define MUI_ABORTWARNING
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "${DLS_PAYLOAD}\LICENSE.txt"
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
VIProductVersion "${DLS_WINDOWS_VERSION}"
VIAddVersionKey /LANG=${LANG_ENGLISH} "ProductName" "Dialogue Listening Studio"
VIAddVersionKey /LANG=${LANG_ENGLISH} "ProductVersion" "${DLS_VERSION}"
VIAddVersionKey /LANG=${LANG_ENGLISH} "FileDescription" "Dialogue Listening Studio Setup"
VIAddVersionKey /LANG=${LANG_ENGLISH} "FileVersion" "${DLS_VERSION}"
VIAddVersionKey /LANG=${LANG_ENGLISH} "LegalCopyright" "Copyright (c) 2026 Kokoro Listening Studio contributors"
!include "${DLS_REMOVE_INCLUDE}"

Function .onInit
  SetShellVarContext current
  StrCpy $INSTDIR "$LOCALAPPDATA\Programs\DialogueListeningStudio-${DLS_VERSION}"
  ${IfNot} ${RunningX64}
    MessageBox MB_ICONSTOP "This setup requires 64-bit Windows." /SD IDOK
    SetErrorLevel 1
    Quit
  ${EndIf}
  ${DisableX64FSRedirection}
  !include "${DLS_CRT_INCLUDE}"
  ${EnableX64FSRedirection}
  IfFileExists "$INSTDIR\*.*" existing
  Return
  existing:
    MessageBox MB_ICONSTOP "This version already has an installation folder. Uninstall the existing copy or move its remaining files first." /SD IDOK
    SetErrorLevel 2
    Quit
  missing_crt:
    ${EnableX64FSRedirection}
    MessageBox MB_ICONSTOP "Install Microsoft Visual C++ v14 Redistributable x64, then run Setup again." /SD IDOK
    SetErrorLevel 1
    Quit
FunctionEnd

Section "Dialogue Listening Studio"
  SetOutPath "$INSTDIR"
  ClearErrors
  File /r "${DLS_PAYLOAD}\*"
  IfErrors failed
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  IfErrors failed
  CreateShortCut "${SHORTCUT}" "$INSTDIR\KokoroListeningStudio.exe"
  IfErrors failed
  WriteRegStr HKCU "${REG_KEY}" "DisplayName" "Dialogue Listening Studio ${DLS_VERSION}"
  WriteRegStr HKCU "${REG_KEY}" "DisplayVersion" "${DLS_VERSION}"
  WriteRegStr HKCU "${REG_KEY}" "DisplayIcon" "$INSTDIR\KokoroListeningStudio.exe"
  WriteRegStr HKCU "${REG_KEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${REG_KEY}" "UninstallString" '$\"$INSTDIR\Uninstall.exe$\"'
  WriteRegDWORD HKCU "${REG_KEY}" "NoModify" 1
  WriteRegDWORD HKCU "${REG_KEY}" "NoRepair" 1
  IfErrors failed done
  failed:
    !insertmacro RemovePayload
    Delete "$INSTDIR\Uninstall.exe"
    Delete "${SHORTCUT}"
    DeleteRegKey HKCU "${REG_KEY}"
    SetOutPath "$LOCALAPPDATA"
    RMDir "$INSTDIR"
    SetErrorLevel 3
    Abort
  done:
SectionEnd

Section "Uninstall"
  SetShellVarContext current
  IfFileExists "$INSTDIR\KokoroListeningStudio.exe" 0 remove
  ClearErrors
  FileOpen $0 "$INSTDIR\KokoroListeningStudio.exe" a
  IfErrors busy
  FileClose $0
  remove:
    !insertmacro RemovePayload
    Delete "${SHORTCUT}"
    DeleteRegKey HKCU "${REG_KEY}"
    Delete "$INSTDIR\Uninstall.exe"
    RMDir "$INSTDIR"
    Goto done
  busy:
    MessageBox MB_ICONSTOP "Close Dialogue Listening Studio before uninstalling." /SD IDOK
    SetErrorLevel 1
    Abort
  done:
SectionEnd
