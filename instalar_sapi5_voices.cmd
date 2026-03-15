@echo off
echo ============================================
echo   INSTALANDO VOCES ONECORE -> SAPI5
echo   (Compatible con Sabina y Helena)
echo ============================================
echo.

SET "SRC=C:\Windows\System32\Speech_OneCore\common"
SET "DST=C:\Windows\System32\Speech\Common"

echo Copiando archivos necesarios...
copy "%SRC%\sapi_onenode.dll" "%DST%" /Y >nul
copy "%SRC%\SpeechModelDownload.exe" "%DST%" /Y >nul
copy "%SRC%\SpeechServiceWinRTApi.ProxyStub.dll" "%DST%" /Y >nul
copy "%SRC%\SpeechRuntime.exe" "%DST%" /Y >nul

echo Registrando sapi.dll...
regsvr32 /s "%DST%\sapi.dll"

echo Agregando voces SABINA y HELENA al Registro...
echo.

:: SABINA ES-MX
reg add "HKLM\SOFTWARE\Microsoft\Speech\Voices\Tokens\TTS_MS_ES_MX_SABINA_11.0" /v "CLSID" /t REG_SZ /d "{179F3D56-1B0B-42B2-A962-59B7FE59FEB1}" /f
reg add "HKLM\SOFTWARE\Microsoft\Speech\Voices\Tokens\TTS_MS_ES_MX_SABINA_11.0" /v "LangDataPath" /t REG_EXPAND_SZ /d "%%windir%%\Speech_OneCore\Engines\TTS\es-MX\ms-mx-sabina" /f
reg add "HKLM\SOFTWARE\Microsoft\Speech\Voices\Tokens\TTS_MS_ES_MX_SABINA_11.0" /v "VoicePath" /t REG_EXPAND_SZ /d "%%windir%%\Speech_OneCore\Engines\TTS\es-MX\ms-mx-sabina" /f

:: HELENA ES-ES
reg add "HKLM\SOFTWARE\Microsoft\Speech\Voices\Tokens\TTS_MS_ES_ES_HELENA_11.0" /v "CLSID" /t REG_SZ /d "{179F3D56-1B0B-42B2-A962-59B7FE59FEB1}" /f
reg add "HKLM\SOFTWARE\Microsoft\Speech\Voices\Tokens\TTS_MS_ES_ES_HELENA_11.0" /v "LangDataPath" /t REG_EXPAND_SZ /d "%%windir%%\Speech_OneCore\Engines\TTS\es-ES\ms-es-helena" /f
reg add "HKLM\SOFTWARE\Microsoft\Speech\Voices\Tokens\TTS_MS_ES_ES_HELENA_11.0" /v "VoicePath" /t REG_EXPAND_SZ /d "%%windir%%\Speech_OneCore\Engines\TTS\es-ES\ms-es-helena" /f

echo ============================================
echo  PROCESO COMPLETADO
echo  Voces disponibles:
echo    - Sabina (es-MX)
echo    - Helena (es-ES)
echo  Ya puedes usarlas en pyttsx3 sin errores.
echo ============================================
pause
