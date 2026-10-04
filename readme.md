# 🤖 Asistente Original Jarvis 1

Asistente virtual desarrollado en Python.

Este documento contiene los pasos necesarios para configurar y ejecutar el proyecto en una PC o laptop nueva.

---

# 📁 Estructura básica

El proyecto debe tener una estructura similar a:

```text
asistente_original_jarvis_1/
│
├── venv/
├── asistente.py
├── requirements.txt
├── memoria_jarvis.json
├── clave_secreta.key
├── archivos multimedia
└── demás archivos del proyecto
```

> ⚠️ La carpeta `venv` NO debe copiarse de una PC a otra.
>
> El entorno virtual debe crearse nuevamente en cada equipo.

Python recomienda recrear el entorno virtual cuando se mueve el proyecto a otra ubicación o equipo, utilizando un archivo `requirements.txt` para recuperar las dependencias.  
Referencia: https://docs.python.org/3/library/venv.html

---

# 1. 🐍 Verificar Python

Abrir la terminal integrada de VS Code dentro de la carpeta del proyecto.

Ejecutar:

```powershell
python --version
```

También se puede comprobar:

```powershell
python -m pip --version
```

---

# 2. 📂 Entrar a la carpeta del proyecto

Ejemplo:

```powershell
cd C:\PROYECTOS\asistente_original_jarvis_1
```

Comprobar:

```powershell
pwd
```

Debe mostrar la carpeta:

```text
C:\PROYECTOS\asistente_original_jarvis_1
```

---

# 3. 🧪 Crear el entorno virtual

Si el proyecto no tiene la carpeta `venv`, ejecutar:

```powershell
python -m venv venv
```

Esto crea:

```text
venv/
├── Scripts/
├── Lib/
├── Include/
└── pyvenv.cfg
```

---

# 4. ▶️ Activar el entorno virtual

En PowerShell:

```powershell

 venv\Scripts\activate

```

Si se activó correctamente, la terminal mostrará:

```text
(venv) PS C:\PROYECTOS\asistente_original_jarvis_1>
```

El `(venv)` al inicio indica que el entorno virtual está activo.

---

# 5. ⚠️ Si PowerShell no permite activar el venv

Si aparece un error relacionado con la ejecución de scripts, ejecutar:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Después volver a ejecutar:

```powershell
 venv\Scripts\activate
```

---

# 6. 📦 Actualizar pip

Con `(venv)` activo:

```powershell
python -m pip install --upgrade pip
```

---

# 7. 📚 Instalar las dependencias

El asistente utiliza diferentes paquetes de Python.

Instalación principal:

```powershell
python -m pip install pyperclip pyautogui pywhatkit requests beautifulsoup4 pillow edge-tts pygame ollama cryptography gTTS SpeechRecognition PyAudio deep-translator
```

También utiliza:

```python
from playsound import playsound
```

---

# 8. 🔊 Instalar playsound

El paquete original `playsound` puede presentar problemas con versiones modernas de Python.

Primero probar:

```powershell
python -m pip install playsound==1.2.2
```

Comprobar:

```powershell
python -c "from playsound import playsound; print('playsound OK')"
```

Si aparece:

```text
playsound OK
```

no es necesario modificar el código.

---

# 9. 🌎 Instalar deep-translator

El asistente utiliza:

```python
from deep_translator import GoogleTranslator
```

Instalar:

```powershell
python -m pip install -U deep-translator
```

Comprobar:

```powershell
python -c "from deep_translator import GoogleTranslator; print('deep-translator OK')"
```

Debe aparecer:

```text
deep-translator OK
```

---

# 10. 🧪 Comprobar todos los paquetes

Con `(venv)` activo:

```powershell
python -c "import pyperclip, pyautogui, pywhatkit, requests, bs4, PIL, edge_tts, pygame, ollama, cryptography, gtts, speech_recognition, playsound, deep_translator; print('TODOS LOS PAQUETES OK')"
```

Si aparece:

```text
TODOS LOS PAQUETES OK
```

las principales dependencias están correctamente instaladas.

---

# 11. 🐍 Configurar Python de VS Code

En VS Code:

```text
Ctrl + Shift + P
```

Buscar:

```text
Python: Select Interpreter
```

Seleccionar:

```text
venv\Scripts\python.exe
```

Debe aparecer algo parecido a:

```text
Python 3.x.x ('venv': venv)
```

Esto es importante para que VS Code utilice las librerías instaladas dentro del entorno virtual.

---

# 12. 🔎 Comprobar que VS Code/Python utiliza el venv

Ejecutar:

```powershell
python -c "import sys; print(sys.executable)"
```

Debe mostrar una ruta similar a:

```text
C:\PROYECTOS\asistente_original_jarvis_1\venv\Scripts\python.exe
```

También:

```powershell
python -m pip --version
```

La ruta debe apuntar al `venv`.

---

# 13. 🧠 Ollama

Ollama es independiente del entorno virtual de Python.

No se instala dentro de:

```text
venv/
```

Comprobar que Ollama está instalado:

```powershell
ollama --version
```

Ver modelos instalados:

```powershell
ollama list
```

El asistente puede utilizar, por ejemplo:

```text
llama3.2:1b
```

Comprobar el modelo:

```powershell
ollama run llama3.2:1b
```

> El modelo de Ollama debe estar instalado en la PC.
>
> `requirements.txt` NO instala los modelos de Ollama.

---

# 14. 📋 Guardar las dependencias del proyecto

Una vez que el asistente funciona correctamente y todos los paquetes están instalados:

```powershell

python -m pip freeze > requirements.txt
```

Esto genera:

```text
requirements.txt
```

El archivo contiene las versiones exactas de los paquetes instalados en el entorno virtual.

Ejemplo:

```text
beautifulsoup4==...
cryptography==...
deep-translator==...
edge-tts==...
gTTS==...
ollama==...
Pillow==...
PyAudio==...
pygame==...
pyautogui==...
pyperclip==...
pywhatkit==...
requests==...
SpeechRecognition==...
```

Python documenta `pip freeze` y `pip install -r requirements.txt` como una forma de reproducir las dependencias de un proyecto.  
Referencia: https://docs.python.org/3/library/venv.html

---

# 15. 💾 Ver el contenido de requirements.txt

Ejecutar:

```powershell
type requirements.txt
```

También se puede abrir directamente desde VS Code:

```text
requirements.txt
```

---

# 16. 💻 Configurar el asistente en otra PC o laptop

NO copiar:

```text
venv/
```

En la nueva PC se debe crear nuevamente.

Primero copiar el proyecto:

```text
asistente_original_jarvis_1/
```

incluyendo:

```text
asistente.py
requirements.txt
memoria_jarvis.json
clave_secreta.key
archivos multimedia
demás archivos necesarios
```

---

# 17. 🆕 Crear el venv en la nueva PC

Abrir VS Code dentro del proyecto.

Ejecutar:

```powershell
python -m venv venv
```

Activar:

```powershell
.\venv\Scripts\Activate.ps1
```

Debe aparecer:

```text
(venv)
```

---

# 18. 📦 Instalar todas las dependencias automáticamente

En lugar de instalar paquete por paquete:

```powershell
python -m pip install -r requirements.txt
```

Esto instalará las versiones especificadas en `requirements.txt`.

---

# 19. 🔊 Verificar playsound

Después de instalar:

```powershell
python -c "from playsound import playsound; print('playsound OK')"
```

Si aparece:

```text
playsound OK
```

correcto.

---

# 20. 🌎 Verificar deep-translator

```powershell
python -c "from deep_translator import GoogleTranslator; print('deep-translator OK')"
```

Debe aparecer:

```text
deep-translator OK
```

---

# 21. 🤖 Verificar Ollama en la nueva PC

Instalar Ollama si todavía no está instalado.

Después:

```powershell
ollama --version
```

Ver modelos:

```powershell
ollama list
```

Si el proyecto utiliza:

```text
llama3.2:1b
```

instalarlo:

```powershell
ollama pull llama3.2:1b
```

Probar:

```powershell
ollama run llama3.2:1b
```

---

# 22. ▶️ Ejecutar Jarvis

Con el entorno virtual activado:

```powershell
python asistente.py
```

También se puede utilizar el botón ▶ de ejecución de VS Code después de seleccionar:

```text
venv\Scripts\python.exe
```

---

# 23. 🛑 Detener el entorno virtual

Cuando se termine de trabajar:

```powershell
deactivate
```

La terminal dejará de mostrar:

```text
(venv)
```

---

# 24. 🔄 Flujo rápido para una PC nueva

Estos son los comandos principales:

```powershell
cd C:\PROYECTOS\asistente_original_jarvis_1
```

```powershell
python -m venv venv
```

```powershell
.\venv\Scripts\Activate.ps1
```

```powershell
python -m pip install --upgrade pip
```

```powershell
python -m pip install -r requirements.txt
```

Configurar en VS Code:

```text
Ctrl + Shift + P
→ Python: Select Interpreter
→ venv\Scripts\python.exe
```

Comprobar Ollama:

```powershell
ollama list
```

Instalar el modelo si falta:

```powershell
ollama pull llama3.2:1b
```

Ejecutar:

```powershell
python asistente.py
```

---

# 25. ⚠️ Problemas comunes

## Error: no se puede activar Activate.ps1

Ejecutar:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Después:

```powershell
.\venv\Scripts\Activate.ps1
```

---

## Error: import no resuelto en VS Code

Comprobar que VS Code utiliza:

```text
venv\Scripts\python.exe
```

Desde:

```text
Ctrl + Shift + P
→ Python: Select Interpreter
```

---

## Error con playsound

Probar:

```powershell
python -m pip install playsound==1.2.2
```

Comprobar:

```powershell
python -c "from playsound import playsound; print('playsound OK')"
```

---

## Falta deep-translator

```powershell
python -m pip install -U deep-translator
```

---

## Ollama no encuentra el modelo

Comprobar:

```powershell
ollama list
```

Instalar:

```powershell
ollama pull llama3.2:1b
```

---

# 26. 📌 Regla importante para este proyecto

No copiar el:

```text
venv/
```

entre computadoras.

Siempre:

```text
PC nueva
   ↓
Crear venv
   ↓
Activar venv
   ↓
pip install -r requirements.txt
   ↓
Configurar Python de VS Code
   ↓
Instalar modelo de Ollama
   ↓
Ejecutar asistente.py
```

El `venv` es específico del entorno donde fue creado y puede contener rutas internas de ese equipo. Por eso Python recomienda recrearlo y utilizar `requirements.txt` para recuperar las dependencias.  

---

# ✅ Configuración completada

El asistente queda preparado para poder trasladarse a otra PC o laptop sin tener que instalar manualmente cada paquete nuevamente.

Archivo importante:

```text
requirements.txt
```

Comando para regenerarlo si se agregan nuevos paquetes:

```powershell
python -m pip freeze > requirements.txt
```

Comando para instalarlo en otra PC:

```powershell
python -m pip install -r requirements.txt
```

Modelo de IA utilizado por Ollama:

```text
llama3.2:1b
```

Comando para instalarlo:

```powershell
ollama pull llama3.2:1b
```

Comando final para ejecutar Jarvis:

```powershell
python asistente.py
```