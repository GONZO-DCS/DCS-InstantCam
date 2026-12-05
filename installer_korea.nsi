; Korea Instant Cam installer
Unicode true
!include "MUI2.nsh"
!include "x64.nsh"

!define APPNAME "Korea Instant Cam"
!define APPVER "1.0.1"
!define REGLAYERS "SOFTWARE\Khronos\OpenXR\1\ApiLayers\Implicit"
!define UNINSTKEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\KoreaInstantCam"

Name "${APPNAME} ${APPVER}"
OutFile "dist/Korea_InstantCam_Setup_v1.0.1.exe"
InstallDir "$PROGRAMFILES64\Korea Instant Cam"
RequestExecutionLevel admin
SetCompressor /SOLID lzma

!define MUI_ABORTWARNING
!define MUI_ICON "res\instantcam_korea.ico"
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_TEXT "Start Korea Instant Cam (tray menu)"
!define MUI_FINISHPAGE_RUN_FUNCTION StartTray
!define MUI_FINISHPAGE_SHOWREADME "$INSTDIR\README.txt"
!define MUI_FINISHPAGE_SHOWREADME_TEXT "Open the quick guide"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

Function StartTray
  Exec '"$WINDIR\explorer.exe" "$INSTDIR\KoreaInstantCam.exe"'
FunctionEnd

Section "!Korea Instant Cam (required)" SecMain
  SectionIn RO
  SetRegView 64
  SetOutPath "$INSTDIR"
  nsExec::Exec 'taskkill /f /im KoreaInstantCam.exe'
  Sleep 300
  retry_dll:
  ClearErrors
  IfFileExists "$INSTDIR\instantcam_korea.dll" 0 dll_free
  Delete "$INSTDIR\instantcam_korea.dll"
  IfErrors 0 dll_free
  MessageBox MB_RETRYCANCEL|MB_ICONEXCLAMATION "The game is still running. Close it, then click Retry." IDRETRY retry_dll
  Abort
  dll_free:
  File "korea\instantcam_korea.dll"
  File "korea\KoreaInstantCam.exe"
  File "korea\XR_APILAYER_instantcam_korea.json"
  File "korea\README.txt"
  File "pkg\shutter.wav"
  File "pkg\empty.wav"
  File "pkg\body.png"
  File "pkg\paper.png"
  File "pkg\ShadowsIntoLight.ttf"
  File "pkg\ShadowsIntoLight-OFL.txt"

  WriteRegDWORD HKLM "${REGLAYERS}" "$INSTDIR\XR_APILAYER_instantcam_korea.json" 0

  WriteUninstaller "$INSTDIR\Uninstall.exe"
  WriteRegStr HKLM "${UNINSTKEY}" "DisplayName" "${APPNAME}"
  WriteRegStr HKLM "${UNINSTKEY}" "DisplayVersion" "${APPVER}"
  WriteRegStr HKLM "${UNINSTKEY}" "DisplayIcon" "$INSTDIR\KoreaInstantCam.exe"
  WriteRegStr HKLM "${UNINSTKEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegStr HKLM "${UNINSTKEY}" "InstallLocation" "$INSTDIR"
  WriteRegDWORD HKLM "${UNINSTKEY}" "NoModify" 1
  WriteRegDWORD HKLM "${UNINSTKEY}" "NoRepair" 1

  CreateDirectory "$SMPROGRAMS\${APPNAME}"
  CreateShortcut "$SMPROGRAMS\${APPNAME}\Korea Instant Cam.lnk" "$INSTDIR\KoreaInstantCam.exe"
  CreateShortcut "$SMPROGRAMS\${APPNAME}\Edit photo captions.lnk" "$INSTDIR\KoreaInstantCam.exe" "/edit"
  CreateShortcut "$SMPROGRAMS\${APPNAME}\Quick guide.lnk" "$INSTDIR\README.txt"
  CreateShortcut "$SMPROGRAMS\${APPNAME}\Photos.lnk" "$PROFILE\Saved Games\Korea Instant Cam\Photos"
  CreateShortcut "$SMPROGRAMS\${APPNAME}\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
  CreateDirectory "$PROFILE\Saved Games\Korea Instant Cam\Photos"
SectionEnd

Section "Desktop shortcut" SecDesktop
  CreateShortcut "$DESKTOP\Korea Instant Cam.lnk" "$INSTDIR\KoreaInstantCam.exe" "" "$INSTDIR\KoreaInstantCam.exe" 0
SectionEnd

!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
  !insertmacro MUI_DESCRIPTION_TEXT ${SecMain} "The camera (VR and flat screen), the tray menu and the caption editor."
  !insertmacro MUI_DESCRIPTION_TEXT ${SecDesktop} "Puts a Korea Instant Cam icon on your desktop."
!insertmacro MUI_FUNCTION_DESCRIPTION_END

Section "Uninstall"
  SetRegView 64
  nsExec::Exec 'taskkill /f /im KoreaInstantCam.exe'
  DeleteRegValue HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "Korea Instant Cam"
  DeleteRegValue HKLM "${REGLAYERS}" "$INSTDIR\XR_APILAYER_instantcam_korea.json"
  Delete "$DESKTOP\Korea Instant Cam.lnk"
  Delete "$INSTDIR\instantcam_korea.dll"
  Delete "$INSTDIR\KoreaInstantCam.exe"
  Delete "$INSTDIR\XR_APILAYER_instantcam_korea.json"
  Delete "$INSTDIR\README.txt"
  Delete "$INSTDIR\shutter.wav"
  Delete "$INSTDIR\empty.wav"
  Delete "$INSTDIR\body.png"
  Delete "$INSTDIR\paper.png"
  Delete "$INSTDIR\ShadowsIntoLight.ttf"
  Delete "$INSTDIR\ShadowsIntoLight-OFL.txt"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  RMDir /r "$SMPROGRAMS\${APPNAME}"
  DeleteRegKey HKLM "${UNINSTKEY}"
SectionEnd
