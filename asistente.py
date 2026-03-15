import webbrowser
import os
import pyperclip
import pyautogui
import datetime
import subprocess
import time
import random
import re
import pywhatkit
import urllib.parse
import requests
from bs4 import BeautifulSoup
import tkinter as tk
from PIL import Image, ImageTk, ImageSequence
import threading
import edge_tts
import asyncio
from playsound import playsound
import ollama
import json
from cryptography.fernet import Fernet
import os
from gtts import gTTS
import sys
from queue import Queue
import uuid
import speech_recognition as sr


cola_voz = Queue()
jarvis_hablando = False
pensando_ollama = False
escuchando = True
ultimo_audio = 0
escuchando_whatsapp = False


def recurso(ruta_relativa):
    try:
        base_path = sys._MEIPASS  # cuando es .exe
    except Exception:
        base_path = os.path.abspath(".")  # cuando es .py normal
    return os.path.join(base_path, ruta_relativa)

busqueda_pendiente = None
microfono_bloqueado = False 

ARCHIVO_MEMORIA = "memoria_jarvis.json"
ARCHIVO_LLAVE = "clave_secreta.key"

historial_conversacion = []  # ya existe
memoria = {}  # almacena datos como tu nombre o preferencias


# --------------------------
# 🔐 GENERAR O CARGAR LLAVE
# --------------------------
def cargar_o_crear_llave():
    if os.path.exists(ARCHIVO_LLAVE):
        with open(ARCHIVO_LLAVE, "rb") as f:
            return Fernet(f.read())
    else:
        key = Fernet.generate_key()
        with open(ARCHIVO_LLAVE, "wb") as f:
            f.write(key)
        return Fernet(key)

fernet = cargar_o_crear_llave()


# --------------------------
# 🔐 GUARDAR MEMORIA ENCRIPTADA
# --------------------------
def guardar_memoria():
    data = {
        "memoria": memoria,
        "historial": historial_conversacion[-25:]
    }

    texto = json.dumps(data, ensure_ascii=False).encode()
    texto_encriptado = fernet.encrypt(texto)

    with open(ARCHIVO_MEMORIA, "wb") as f:
        f.write(texto_encriptado)

    print("🧠 Memoria guardada y encriptada correctamente.")


# --------------------------
# 🔐 CARGAR MEMORIA ENCRIPTADA
# --------------------------
def cargar_memoria():
    global memoria, historial_conversacion

    if not os.path.exists(ARCHIVO_MEMORIA):
        print("🧠 No hay memoria previa.")
        return

    try:
        with open(ARCHIVO_MEMORIA, "rb") as f:
            texto_encriptado = f.read()

        texto = fernet.decrypt(texto_encriptado)
        data = json.loads(texto.decode())

        memoria = data.get("memoria", {})
        historial_conversacion = data.get("historial", [])

        print("🧠 Memoria cargada:", memoria)

    except Exception as e:
        print("⚠️ Error cargando memoria:", e)
        memoria = {}
        historial_conversacion = []



class InterfazJarvisAnimada:
    def __init__(self):
        self.ventana = tk.Tk()
        self.ventana.title("JARVIS HUD")
        ancho, alto = 400, 400
        self.centrar_ventana_en_pantalla(ancho, alto)

        self.ventana.resizable(False, False)

        # 🔵 Ventana sin bordes y transparente
        self.ventana.overrideredirect(True)
        self.ventana.wm_attributes("-transparentcolor", "black")
        self.ventana.configure(bg="black")

        # 🔥 FORZAR CÁLCULO REAL DE TAMAÑO
        self.ventana.update_idletasks()

        # ===============================
        # 🎞️ CARGAR GIF
        # ===============================
        self.gif = Image.open(recurso("jarvis4.gif"))
        self.frames = [
            ImageTk.PhotoImage(frame.copy().convert("RGBA"))
            for frame in ImageSequence.Iterator(self.gif)
        ]

        self.frame_index = 0

        # ===============================
        # ✅ GIF CENTRADO REAL
        # ===============================
        self.label_imagen = tk.Label(self.ventana, bg="black", bd=0)

        self.label_imagen.place(
            x=self.ventana.winfo_width() // 2,
            y=self.ventana.winfo_height() // 2,
            anchor="center"
        )

        # ===============================
        # 📝 TEXTO
        # ===============================
        self.estado = tk.Label(
            self.ventana,
            text="Esperando comando...",
            fg="cyan",
            bg="black",
            font=("Courier", 14)
        )
        self.estado.place(relx=0.5, rely=0.9, anchor="center")

        self.animar()

    def animar(self):
        frame = self.frames[self.frame_index]
        self.label_imagen.config(image=frame)
        self.frame_index = (self.frame_index + 1) % len(self.frames)
        self.ventana.after(80, self.animar)

    def actualizar_estado(self, texto):
        self.ventana.after(0, lambda: self.estado.config(text=texto))
        
        
    def centrar_ventana_en_pantalla(self, ancho, alto):
        self.ventana.update_idletasks()

        pantalla_ancho = self.ventana.winfo_screenwidth()
        pantalla_alto = self.ventana.winfo_screenheight()

        x = (pantalla_ancho // 2) - (ancho // 2)
        y = (pantalla_alto // 2) - (alto // 2)

        self.ventana.geometry(f"{ancho}x{alto}+{x}+{y}")
        
    def cambiar_color_texto(self, estado):
        colores = {
            "escuchando": "cyan",
            "Esperando": "lime",
            "pensando": "#b084ff",
            "microfono_activado": "green",
            "microfono_desactivado": "red",
            "hablando": "#00ff88"
        }

        color = colores.get(estado, "cyan")
        self.estado.config(fg=color)
        
    def mostrar_texto_escuchado(self, texto):
        self.ventana.after(
            0,
            lambda: self.estado.config(text=f"🎧 Escuchado: {texto}")
        )
        
    def flash_blanco(self, repeticiones=2, duracion=80):
        def flash(contador=0):
            if contador >= repeticiones * 2:
                self.ventana.configure(bg="black")
                return

            color = "white" if contador % 2 == 0 else "black"
            self.ventana.configure(bg=color)
            self.ventana.after(duracion, lambda: flash(contador + 1))

        flash()
        
    def vibrar(self, intensidad=10, repeticiones=15, velocidad=20):
        x = self.ventana.winfo_x()
        y = self.ventana.winfo_y()

        def mover(i=0):
            if i >= repeticiones:
                self.ventana.geometry(f"+{x}+{y}")
                return

            desplazamiento = intensidad if i % 2 == 0 else -intensidad
            self.ventana.geometry(f"+{x + desplazamiento}+{y}")
            self.ventana.after(velocidad, lambda: mover(i + 1))

        mover()
        
def efecto_explosion():
    jarvis_ui.flash_blanco(repeticiones=4, duracion=60)
    jarvis_ui.vibrar(intensidad=20, repeticiones=25, velocidad=15)


# Registrar Brave como navegador personalizado
brave_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
webbrowser.register('brave', None, webbrowser.BackgroundBrowser(brave_path))

# ============================
#   NUEVA VOZ JARVIS CON EDGE-TTS
# ============================

VOZ_JARVIS = VOZ_JARVIS = "es-VE-SebastianNeural"  # Cambia aquí si quieres otra voz

async def hablar_async(texto):
    texto = limpiar_texto_tts(texto)
    if not texto:
        return

    archivo = "jarvis.mp3"

    try:
        tts = edge_tts.Communicate(
            texto,
            VOZ_JARVIS,
            rate="+0%",
            volume="+0%"
        )

        await tts.save(archivo)

        if not os.path.exists(archivo) or os.path.getsize(archivo) == 0:
            raise Exception("Audio vacío")

        playsound(archivo)

    except Exception as e:
        print("❌ Edge-TTS falló:", e)

    finally:
        if os.path.exists(archivo):
            os.remove(archivo)

            
def limpiar_texto_tts(texto: str) -> str:
    texto = texto.replace("\n", " ")
    texto = texto.replace("fin del mensaje", "")
    texto = texto.replace("fin del", "")
    texto = texto.strip()
    return texto[:250]  # límite seguro

def hablar_idioma(texto, lang):
    texto = limpiar_texto_tts(texto)
    if not texto:
        return

    archivo = f"jarvis_{lang}.mp3"

    try:
        tts = gTTS(text=texto, lang=lang)
        tts.save(archivo)
        playsound(archivo)

    except Exception as e:
        print("❌ Error TTS idioma:", e)

    finally:
        if os.path.exists(archivo):
            os.remove(archivo)


def hablar(texto):
    texto = limpiar_texto_tts(texto)
    if texto:
        cola_voz.put(texto)
        
def procesar_voz():
    global jarvis_hablando, escuchando, ultimo_audio

    while True:
        texto = cola_voz.get()
        archivo = "jarvis_audio.mp3"

        try:
            jarvis_hablando = True
            escuchando = False   # 🔇 MIC OFF

            tts = gTTS(text=texto, lang="es")
            tts.save(archivo)

            playsound(archivo)  # ⬅️ BLOQUEANTE

            ultimo_audio = time.time()
            time.sleep(0.3)     # margen anti-eco

        finally:
            jarvis_hablando = False
            time.sleep(0.6)        # 🔒 margen real anti-eco
            escuchando = True

            if os.path.exists(archivo):
                os.remove(archivo)   # 🧹 LIMPIEZA REAL
                
def escuchar_whatsapp(duracion=20):
    r = sr.Recognizer()

    with sr.Microphone() as source:
        print("Escuchando respuesta de WhatsApp...")

        r.pause_threshold = 1.5        # espera pausas más largas
        r.energy_threshold = 300       # evita ruido
        r.dynamic_energy_threshold = True

        r.adjust_for_ambient_noise(source, duration=6)

        try:
            audio = r.listen(source, timeout=7, phrase_time_limit=duracion)

            texto = r.recognize_google(
                audio,
                language="es-ES",
                show_all=False
            )

            print("WhatsApp escuchó:", texto)

            return texto.lower()

        except sr.WaitTimeoutError:
            print("No hablaste.")
            return ""

        except sr.UnknownValueError:
            print("No entendí.")
            return ""

        except Exception as e:
            print("Error:", e)
            return ""
        
def corregir_texto(texto):

    correcciones = {
        "maana": "mañana",
        "cumpleaos": "cumpleaños",
        "anos": "años",
        "feliz cumple": "feliz cumpleaños"
    }

    for error, correcto in correcciones.items():
        texto = texto.replace(error, correcto)

    return texto
                
def enviar_whatsapp_web():
    global escuchando_whatsapp
    escuchando_whatsapp = True
    try:
        hablar("¿A quién desea enviar el mensaje?")
        time.sleep(1.5)
        contacto = escuchar_whatsapp()

        if not contacto:
            hablar("No escuché el nombre.")
            return

        while True:

            hablar(f"¿Qué mensaje desea enviar a {contacto}?")
            time.sleep(1.5)
            mensaje = escuchar_whatsapp(duracion=20)

            if not mensaje:
                hablar("No escuché el mensaje.")
                return

            hablar(f"El mensaje es: {mensaje}. ¿Desea enviarlo o modificarlo?")
            time.sleep(1.5)
            confirmacion = escuchar_whatsapp()

            if any(p in confirmacion for p in ["modificar", "cambiar", "corregir"]):
                hablar("De acuerdo, diga nuevamente el mensaje.")
                continue
            
            elif any(p in confirmacion for p in ["enviar", "si", "sí", "confirmar", "ok"]):
                break

            else:
                hablar("No entendí. Puede decir enviar o modificar.")
            time.sleep(1.5)
        hablar("Abriendo WhatsApp.")

        os.system("start whatsapp:")
        time.sleep(8)

        # abrir buscador
        pyautogui.hotkey("ctrl","f")
        time.sleep(2)

        # escribir contacto
        pyautogui.write(contacto, interval=0.05)
        time.sleep(2)

        pyautogui.press("enter")
        time.sleep(3)
        
        # corregir texto reconocido
        mensaje = corregir_texto(mensaje)

        # escribir mensaje
        # copiar mensaje al portapapeles
        pyperclip.copy(mensaje)

        # pegar mensaje
        pyautogui.hotkey("ctrl", "v")

        time.sleep(1)

        # enviar
        pyautogui.press("enter")

        hablar("Mensaje enviado señor.")
        escuchando_whatsapp = False

    except Exception as e:
        print(e)
        hablar("Hubo un problema enviando el mensaje.")
        
def interpretar_whatsapp(comando):
    comando = comando.lower()

    if "dile a" in comando and "que" in comando:

        try:
            parte = comando.split("dile a")[1]

            contacto = parte.split("que")[0].strip()

            mensaje = parte.split("que")[1].strip()

            return contacto, mensaje

        except:
            return None, None

    return None, None

def llamar_whatsapp():

    global escuchando_whatsapp
    escuchando_whatsapp = True

    try:

        hablar("¿A quién desea llamar por WhatsApp?")
        time.sleep(1.5)

        contacto = escuchar_whatsapp(duracion=6)

        if not contacto:
            hablar("No escuché el nombre.")
            return

        hablar(f"Llamando a {contacto}")

        os.system("start whatsapp:")
        time.sleep(8)

        # buscar contacto
        pyautogui.hotkey("ctrl", "f")
        time.sleep(2)

        pyperclip.copy(contacto)
        pyautogui.hotkey("ctrl", "v")

        time.sleep(2)

        pyautogui.press("enter")
        time.sleep(4)

        
        # abrir menú llamar
        boton_llamar = pyautogui.locateCenterOnScreen("llamar.png", confidence=0.6)

        if boton_llamar:

            pyautogui.click(boton_llamar)
            time.sleep(2)

            # mover al botón voz
            pyautogui.moveRel(0,90)
            pyautogui.click()

            hablar("Llamada iniciada señor.")

        else:

            hablar("No encontré el botón llamar.")

    except Exception as e:
        print(e)
        hablar("No pude iniciar la llamada.")

    escuchando_whatsapp = False


            
def reproducir_aplausos():
    global jarvis_hablando, escuchando, ultimo_audio

    archivo = recurso("aplausos.mp3")

    if not os.path.exists(archivo):
        hablar("No encontré el archivo de aplausos, señor.")
        return

    try:
        jarvis_hablando = True
        escuchando = False
        jarvis_ui.actualizar_estado("👏 Aplausos")

        playsound(archivo)

        ultimo_audio = time.time()
        time.sleep(0.3)

    except Exception as e:
        print("Error reproduciendo aplausos:", e)

    finally:
        jarvis_hablando = False

        if not microfono_bloqueado:
            escuchando = True
            jarvis_ui.cambiar_color_texto("Esperando")
            jarvis_ui.actualizar_estado("Esperando comando...")
        else:
            escuchando = False
            jarvis_ui.cambiar_color_texto("microfono_desactivado")
            jarvis_ui.actualizar_estado("🎙️ Micrófono desactivado")

        
def reproducir_risas():
    global jarvis_hablando, escuchando, ultimo_audio

    archivo = recurso("risas.mp3")

    if not os.path.exists(archivo):
        hablar("No encontré el archivo de risas, señor.")
        return

    try:
        jarvis_hablando = True
        escuchando = False
        jarvis_ui.actualizar_estado("😂 Riendo")

        playsound(archivo)

        ultimo_audio = time.time()
        time.sleep(0.3)

    except Exception as e:
        print("Error reproduciendo risas:", e)

    finally:
        jarvis_hablando = False

        if not microfono_bloqueado:
            escuchando = True
            jarvis_ui.cambiar_color_texto("Esperando")
            jarvis_ui.actualizar_estado("Esperando comando...")
        else:
            escuchando = False
            jarvis_ui.cambiar_color_texto("microfono_desactivado")
            jarvis_ui.actualizar_estado("🎙️ Micrófono desactivado")
            
def reproducir_snap_tony():
    global jarvis_hablando, escuchando, ultimo_audio

    audio_tony = recurso("tony_stark_snap.mp3")
    efecto_explosion()
    audio_explosion = recurso("explosion.mp3")

    if not os.path.exists(audio_tony):
        hablar("No encontré el audio de Tony Stark, señor.")
        return

    if not os.path.exists(audio_explosion):
        hablar("No encontré el audio de la explosión, señor.")
        return

    try:
        jarvis_hablando = True
        escuchando = False

        jarvis_ui.actualizar_estado("🫰 Yo soy Iron Man...")

        # 🔊 1️⃣ Tony Stark
        playsound(audio_tony)

        time.sleep(0.1)  # pausa dramática mínima

        # 2️⃣ EXPLOSIÓN VISUAL
        efecto_explosion()
        # 💥 2️⃣ Explosión
        jarvis_ui.actualizar_estado("💥")
        playsound(audio_explosion)

        ultimo_audio = time.time()

    except Exception as e:
        print("❌ Error reproduciendo snap:", e)

    finally:
        jarvis_hablando = False

        if not microfono_bloqueado:
            escuchando = True
            jarvis_ui.cambiar_color_texto("Esperando")
            jarvis_ui.actualizar_estado("Esperando comando...")
        else:
            escuchando = False
            jarvis_ui.cambiar_color_texto("microfono_desactivado")
            jarvis_ui.actualizar_estado("🎙️ Micrófono desactivado")
            
from deep_translator import GoogleTranslator
import speech_recognition as sr


            
def traducir_y_hablar(comando):
    """
    Detecta: 'cómo se dice X en Y' y lo dice con voz del idioma.
    No abre navegador.
    """
    try:
        patron = re.search(r"(?:cómo se dice|como se dice)\s+(.+?)\s+(?:en|al)\s+(.+)", comando, re.IGNORECASE)
        if not patron:
            return False

        texto_a_traducir = patron.group(1).strip(" ?¡!.,")
        idioma_destino = patron.group(2).strip(" ?¡!.,").lower()

        idiomas = {
            "chino": "zh-CN",
            "mandarín": "zh-CN",
            "ingles": "en", "inglés": "en",
            "frances": "fr", "francés": "fr",
            "aleman": "de", "alemán": "de",
            "italiano": "it",
            "portugues": "pt", "portugués": "pt",
            "ruso": "ru",
            "japones": "ja", "japonés": "ja",
            "coreano": "ko",
            "arabe": "ar", "árabe": "ar",
            "español": "es"
        }

        lang_code = idiomas.get(idioma_destino)
        if not lang_code:
            hablar(f"No tengo configurado el idioma {idioma_destino}. Dime otro, señor.")
            return True

        # Traducción rápida (sin Google web, solo API)
        headers = {"User-Agent": "Mozilla/5.0"}
        texto_codificado = urllib.parse.quote_plus(texto_a_traducir)

        url = (
            "https://translate.googleapis.com/translate_a/single"
            f"?client=gtx&sl=auto&tl={lang_code}&dt=t&q={texto_codificado}"
        )

        resp = requests.get(url, headers=headers, timeout=6)
        traduccion = resp.json()[0][0][0].strip()

        # 1) decir la palabra/frase en el idioma destino (voz extranjera)
        hablar_idioma(traduccion, lang_code)

        # 2) luego explicarlo en español
        hablar(f"'{texto_a_traducir}' en {idioma_destino} se dice: {traduccion}.")
        return True

    except Exception as e:
        print("❌ Error en traducir_y_hablar:", e)
        hablar("Tuve un problema traduciendo, señor.")
        return True






def responder_frase_motivadora():
    frases = [
        "El éxito es la suma de pequeños esfuerzos repetidos cada día.",
        "No espere el momento perfecto, hágalo perfecto ahora.",
        "Recuerde, señor: incluso el hierro más fuerte se forja en fuego.",
        "¿Sabía que la paciencia es una forma de poder, señor?",
        "Dicen que el universo conspira a favor de quienes actúan con determinación."
    ]
    hablar(random.choice(frases))
    
def modo_traduccion():
    r = sr.Recognizer()

    hablar("Modo traducción activado. Para salir diga salir, detener o terminar.")

    while True:
        try:
            with sr.Microphone() as source:
                print("Escuchando...")
                audio = r.listen(source)

            texto = r.recognize_google(audio)
            texto = texto.lower().strip()

            print("Detectado:", texto)

            # PALABRAS PARA SALIR
            palabras_salida = ["salir", "terminar", "detener", "parar", "cancelar"]

            if any(p in texto for p in palabras_salida):
                hablar("Saliendo del modo traducción.")
                break

            traduccion = GoogleTranslator(source='auto', target='es').translate(texto)

            print("Traducción:", traduccion)
            hablar(traduccion)

        except sr.UnknownValueError:
            print("No entendí el audio")
        except Exception as e:
            print("Error:", e)

    
def escuchar_comando(silencioso=False):
    global jarvis_hablando, pensando_ollama, escuchando, ultimo_audio

    if not escuchando:
        return ""

    if jarvis_hablando or pensando_ollama:
        return ""

    if time.time() - ultimo_audio < 1.5:
        return ""

    r = sr.Recognizer()
    r.pause_threshold = 1.8
    r.energy_threshold = 250

    with sr.Microphone() as source:
        if time.time() - ultimo_audio > 2:
            r.adjust_for_ambient_noise(source, duration=0.6)

        try:
            audio = r.listen(source, timeout=25, phrase_time_limit=30)
            comando = r.recognize_google(audio, language='es-PE')
            print(f"Usted dijo: {comando}")
            return comando.lower()
        except:
            return ""


def obtener_primer_video_youtube(busqueda):
    try:
        query = urllib.parse.quote_plus(busqueda)
        url = f"https://www.youtube.com/results?search_query={query}"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
            "Accept-Language": "es-ES,es;q=0.9"
        }

        r = requests.get(url, headers=headers, timeout=10)
        html = r.text

        # Buscar el primer videoId dentro del HTML (ytInitialData)
        m = re.search(r'"videoId":"([a-zA-Z0-9_-]{11})"', html)
        if not m:
            return None

        video_id = m.group(1)
        return f"https://www.youtube.com/watch?v={video_id}"

    except Exception as e:
        print("Error al buscar video:", e)
        return None
    
def buscar_en_google_es(consulta):
    """
    Busca información en Google o DuckDuckGo.
    Soporta traducción 'cómo se dice ... en ...' con pronunciación del idioma.
    """
    try:
        import urllib.parse, requests, time, tempfile, os, pygame, re
        from bs4 import BeautifulSoup
        from gtts import gTTS

        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

        # 🈶 Detección de traducción
        patron = re.search(r"(?:cómo se dice|como se dice)\s+(.*?)\s+(?:en|al)\s+(.*)", consulta, re.IGNORECASE)
        if patron:
            texto_a_traducir = patron.group(1).strip()
            idioma_destino = patron.group(2).strip().lower()

            idiomas = {
                "chino": "zh-CN", "inglés": "en", "ingles": "en", "francés": "fr",
                "frances": "fr", "alemán": "de", "aleman": "de", "italiano": "it",
                "portugués": "pt", "ruso": "ru", "japonés": "ja", "japones": "ja",
                "coreano": "ko", "árabe": "ar", "arabe": "ar", "español": "es"
            }
            lang_code = idiomas.get(idioma_destino, "en")

            info_extra = {
                "chino": "El chino mandarín es el idioma más hablado del mundo, señor.",
                "inglés": "El inglés es considerado el idioma universal de la comunicación.",
                "japonés": "El japonés se habla principalmente en Japón y usa tres alfabetos distintos.",
                "francés": "El francés es conocido como el idioma del amor, señor.",
                "alemán": "El alemán es un idioma estructurado y preciso, señor."
            }
            if idioma_destino in info_extra:
                hablar(info_extra[idioma_destino])
                time.sleep(2)

            texto_codificado = urllib.parse.quote_plus(texto_a_traducir)
            url = (
                f"https://translate.googleapis.com/translate_a/single?"
                f"client=gtx&sl=auto&tl={lang_code}&dt=t&q={texto_codificado}"
            )

            resp = requests.get(url, headers=headers, timeout=5)
            traduccion = resp.json()[0][0][0].strip()

            # 🗣️ Reproduce voz extranjera con pygame (sin errores)
            if lang_code != "es":
                try:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
                        tts = gTTS(text=traduccion, lang=lang_code)
                        tts.save(f.name)
                        from playsound import playsound

                        try:
                            playsound(f.name)
                        except Exception as e:
                            print("⚠️ No se pudo reproducir la voz extranjera:", e)
                        finally:
                            os.remove(f.name)

                except Exception as e:
                    print("⚠️ No se pudo reproducir la voz extranjera:", e)

            hablar(f"'{texto_a_traducir}' en {idioma_destino} se dice {traduccion}.")
            enlace = f"https://translate.google.com/?sl=auto&tl={lang_code}&text={texto_codificado}"
            return f"'{texto_a_traducir}' en {idioma_destino} se dice {traduccion}.", enlace

        # 🌍 Búsqueda normal (no traducción)
        consulta_codificada = urllib.parse.quote_plus(consulta)
        url_google = f"https://www.google.com/search?q={consulta_codificada}&hl=es"
        resp = requests.get(url_google, headers=headers, timeout=8)
        soup = BeautifulSoup(resp.text, "html.parser")

        # Intentar extraer respuesta de los principales selectores
        texto = None
        for selector in [
            "div.BNeawe.s3v9rd.AP7Wnd",
            "span.hgKElc",
            "div[data-attrid]",
            "div[jsname='vk_c']",
            "div.VwiC3b"
        ]:
            c = soup.select_one(selector)
            if c:
                texto = c.get_text(" ", strip=True)
                if len(texto.split()) > 5:
                    break

        # Si Google no devuelve texto, usar DuckDuckGo como respaldo
        if not texto:
            url_ddg = f"https://duckduckgo.com/html/?q={consulta_codificada}&kl=es-es"
            resp = requests.get(url_ddg, headers=headers, timeout=8)
            soup = BeautifulSoup(resp.text, "html.parser")
            resultado = soup.select_one(".result__snippet")
            if resultado:
                texto = resultado.get_text(" ", strip=True)

        if texto:
            return texto, url_google

        # Si no hay ningún resultado útil
        return f"No encontré información exacta sobre {consulta}, señor.", url_google

    except Exception as e:
        print("❌ Error en buscar_en_google_es:", e)
        return "Tuve un problema buscando la información, señor.", None
    
def analizar_y_guardar_info(texto):
    global memoria

    # Nombre del usuario
    if "mi nombre es" in texto:
        memoria["nombre_usuario"] = texto.replace("mi nombre es", "").strip()

    # Nombres de familiares
    if "mi mamá se llama" in texto or "mi mama se llama" in texto:
        memoria["nombre_mama"] = texto.split("se llama")[-1].strip()

    if "mi papá se llama" in texto or "mi papa se llama" in texto:
        memoria["nombre_papa"] = texto.split("se llama")[-1].strip()

    if "mi hermano se llama" in texto:
        memoria["nombre_hermano"] = texto.split("se llama")[-1].strip()

    if "mi hermana se llama" in texto:
        memoria["nombre_hermana"] = texto.split("se llama")[-1].strip()

    # Edad del usuario
    if "tengo" in texto and "años" in texto:
        try:
            edad = [int(s) for s in texto.split() if s.isdigit()][0]
            memoria["edad"] = edad
        except:
            pass

    # Guardar cumpleaños
    if "mi cumpleaños es" in texto:
        memoria["cumpleaños"] = texto.replace("mi cumpleaños es", "").strip()

    # Guardar actividades
    if "recuérdame" in texto or "recordarme" in texto:
        if "que" in texto:
            actividad = texto.split("que")[-1].strip()
            memoria.setdefault("actividades", []).append(actividad)

    # Guardar correos
    if "mi correo es" in texto:
        correo = texto.replace("mi correo es", "").strip()
        memoria["correo"] = correo

    # Guardar contraseñas ENCRIPTADAS
    if "mi contraseña es" in texto or "mi clave es" in texto:
        clave = texto.split("es")[-1].strip()
        memoria["password"] = clave  # se encripta automáticamente al guardar

    guardar_memoria()

    
def responder_con_ollama(pregunta):
    global historial_conversacion, memoria, pensando_ollama

    pensando_ollama = True   # 🔒 MIC OFF
    try:
        analizar_y_guardar_info(pregunta)

        contexto_memoria = (
            "Información importante sobre el usuario que debes recordar para siempre: "
            + json.dumps(memoria, ensure_ascii=False)
        )

        historial_conversacion.append({
            "role": "user",
            "content": contexto_memoria + "\n" + pregunta
        })

        respuesta = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": "llama3.2:3b",
                "messages": historial_conversacion,
                "stream": False
            },
            timeout=180
        )

        contenido = respuesta.json()["message"]["content"]

        historial_conversacion.append({
            "role": "assistant",
            "content": contenido
        })

        guardar_memoria()
        return contenido

    except Exception as e:
        return f"Error al comunicar con Ollama: {e}"

    finally:
        pensando_ollama = False   # 🔓 MIC ON (CLAVE)



def escuchar_comando_largo():
    r = sr.Recognizer()
    r.pause_threshold = 2.2
    r.energy_threshold = 250
    r.dynamic_energy_threshold = True

    with sr.Microphone() as source:
        hablar("Modo dictado activado, señor. Puede hablar todo lo que desee. Diga 'fin del mensaje' para terminar.")
        r.adjust_for_ambient_noise(source, duration=1.0)

        partes = []

        while True:
            try:
                audio = r.listen(source, timeout=20, phrase_time_limit=20)
                texto = r.recognize_google(audio, language="es-PE").lower()
                print("Fragmento:", texto)
                partes.append(texto)

                if "fin del mensaje" in texto:
                    break
            
            except:
                break

        resultado = " ".join(partes).replace("fin del mensaje", "").strip()
        return resultado


def ejecutar_comando(comando):
    global busqueda_pendiente
        # ✅ TRADUCCIÓN DIRECTA (sin navegador)
    if "cómo se dice" in comando or "como se dice" in comando:
        if traducir_y_hablar(comando):
            return

    
    # 🧠 Si hay una búsqueda pendiente
    if busqueda_pendiente == "google":
        consulta = comando.strip()
        if consulta:
            hablar(f"Buscando {consulta} en Google, señor.")
            resumen, enlace = buscar_en_google_es(consulta)

            # Evitar que repita la traducción dos veces
            if resumen and not resumen.lower().startswith(("'", "la traducción", "en ")):
                hablar(resumen)
            elif not resumen:
                hablar("No encontré un resumen directo, señor, pero abrí los resultados en su navegador.")


            # Si no hay enlace, usar búsqueda directa en Google (forzado en español)
            if not enlace:
                enlace = f"https://www.google.com/search?q={urllib.parse.quote(consulta)}&hl=es"

            # Abrir Google Chrome con la búsqueda
            try:
                chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
                consulta_codificada = urllib.parse.quote(consulta)
                enlace = f"https://www.google.com/search?q={consulta_codificada}&hl=es"
                comando_chrome = f'"{chrome_path}" --new-window "{enlace}" --no-first-run --no-default-browser-check'
                # Espera a que Sabina termine de hablar antes de abrir
                time.sleep(3)
                subprocess.Popen(comando_chrome, shell=True)

            except Exception as e:
                print("⚠️ Error abriendo Chrome:", e)
                webbrowser.open(enlace)

        else:
            hablar("No escuché lo que quería buscar, señor.")

        busqueda_pendiente = None
        return


    # 🎵 Reproducir en YouTube
    if "reproducir en youtube" in comando or "abrir youtube" in comando:
        cancion = comando.replace("reproducir en youtube", "").replace("abrir youtube", "").strip()
        if cancion:
            hablar(f"Reproduciendo {cancion} en YouTube, señor.")
            link = obtener_primer_video_youtube(cancion)
            if link:
                try:
                    brave_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
                    webbrowser.register('brave', None, webbrowser.BackgroundBrowser(brave_path))
                    webbrowser.get('brave').open_new_tab(link)
                except:
                    webbrowser.open(link)
            else:
                hablar("No pude encontrar el video, señor.")
        else:
            hablar("¿Qué desea reproducir exactamente, señor?")
            
    elif "pausar video" in comando:
        hablar("Pausando video, señor.")
        pyautogui.press("k")

    elif "reanudar video" in comando or "continuar video" in comando:
        hablar("Reanudando video, señor.")
        pyautogui.press("k")

    elif "adelantar video" in comando:
        hablar("Adelantando 10 segundos.")
        pyautogui.press("l")

    elif "retroceder video" in comando:
        hablar("Retrocediendo 10 segundos.")
        pyautogui.press("j")

    elif "cerrar video" in comando or "cerrar youtube" in comando:
        hablar("Cerrando la pestaña de video, señor.")
        pyautogui.hotkey("ctrl", "w")

#----- 🌐 Control de pestañas del navegador------

    elif "pestaña siguiente" in comando or "siguiente pestaña" in comando:
        hablar("Cambiando a la pestaña siguiente")
        pyautogui.hotkey("ctrl", "tab")

    elif "pestaña anterior" in comando or "anterior pestaña" in comando:
        hablar("Volviendo a la pestaña anterior")
        pyautogui.hotkey("ctrl", "shift", "tab")

    # 🪟 Control de ventanas
    elif "ventana siguiente" in comando or "siguiente ventana" in comando:
        hablar("Cambiando a la ventana siguiente")
        pyautogui.hotkey("alt", "tab")

    elif "ventana anterior" in comando or "anterior pestaña" in comando:
        hablar("Volviendo a la ventana anterior")
        pyautogui.hotkey("alt", "shift", "tab")
        
#----- COMANDO PARA SONIDO DE APLAUSOS------    
        
    elif "aplausos" in comando or "aplaude" in comando or "jarvis aplaude" in comando or "aplaude jarvis porfavor" in comando or "porfavor jarvis aplaude" in comando:
        reproducir_aplausos()
        
#----- COMANDO PARA SONIDO DE RISAS------  
        
    elif "risas" in comando or "ríe" in comando or "risa" in comando or "jarvis riete" in comando or "riete jarvis" in comando:
        reproducir_risas()
        
#----- COMANDO PARA TONY STARK------ 
    elif "yo soy airon man" in comando or "yo soy iron man" in comando or "airon man" in comando:
        reproducir_snap_tony()
    
#----- COMANDO PARA MANDAR MENSAJES POR WASSAP------ 
        
    elif "enviar mensaje por whatsapp" in comando or "mensaje por whatsapp" in comando:
        enviar_whatsapp_web()
        
    elif "llamar por whatsapp" in comando or "llamar en whatsapp" in comando or "haz una llamada" in comando:
        llamar_whatsapp()
        
#----- COMANDO PARA TRADUCIR------ 
        
    elif "traducción" in comando:
        modo_traduccion()
        
#----- COMANDO PARA 🔊 CONTROL DE VOLUMEN------

    elif "subir volumen" in comando:
        hablar("Subiendo volumen")
        pyautogui.press("volumeup")

    elif "bajar volumen" in comando:
        hablar("Bajando volumen")
        pyautogui.press("volumedown")

    elif "silenciar volumen" in comando or "silenciar" in comando:
        hablar("Volumen silenciado")
        pyautogui.press("volumemute")

    # ⬇️ Minimizar o ⬆️ restaurar ventana
    elif "minimizar ventana" in comando:
        hablar("Minimizando la ventana activa")
        pyautogui.hotkey("win", "down")

    elif "restaurar ventana" in comando:
        hablar("Restaurando la ventana activa")
        pyautogui.hotkey("win", "up")

    # 🖱️ Seleccionar todo
    elif "seleccionar todo" in comando or "seleccionar" in comando:
        hablar("Seleccionando todo")
        pyautogui.hotkey("ctrl", "a")
        
    #----- COMANDO PARA PARA CUALQUIER INFORMACION DENTRO DE GOOGLE------
        
    elif ("buscar en google" in comando) or ("buscar" in comando) or ("qué es" in comando) or ("quién es" in comando) or ("busca" in comando) or ("cómo puedo" in comando):
                                                                                            
        # Normalizar la consulta quitando prefijos
        consulta = comando
        for pref in ["buscar en google", "buscar", "qué es", "que es", "quién es", "quien es", "cómo se dice", "como se dice"]:
            consulta = consulta.replace(pref, "")
        consulta = consulta.strip()

        if not consulta:
            hablar("¿Qué desea que busque en Google, señor?")
            busqueda_pendiente = "google"
        else:
            # Jarvis avisa primero
            hablar(f"Buscando {consulta} en Google, señor.")

            # 🔹 Espera hasta que Sabina termine antes de continuar
            
            time.sleep(0.1)

            # Hace la búsqueda
            resumen, enlace = buscar_en_google_es(consulta)

            # 🔹 Espera nuevamente si Sabina sigue hablando
           
            time.sleep(0.1)

            # Si hay resumen, lo dice
            if resumen and not resumen.lower().startswith(("'", "en ")):
                hablar(resumen)
            elif not resumen:
                hablar("No encontré un resumen directo, señor, pero abrí los resultados en su navegador.")

            # 🔹 Espera hasta que termine de hablar antes de abrir el navegador
            
            time.sleep(0.1)

            # Si no hay enlace, usar búsqueda directa
            if not enlace:
                enlace = f"https://www.google.com/search?q={urllib.parse.quote(consulta)}&hl=es"

            # ✅ Abrir Google Chrome (cuando ya terminó de hablar)
            try:
                chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
                consulta_codificada = urllib.parse.quote(consulta)
                enlace = f"https://www.google.com/search?q={consulta_codificada}&hl=es"
                comando_chrome = f'"{chrome_path}" --new-window "{enlace}" --no-first-run --no-default-browser-check'
                subprocess.Popen(comando_chrome, shell=True)
            except Exception as e:
                print("⚠️ Error abriendo Chrome:", e)
                webbrowser.open(enlace)

#----LIMPIAR PAPELERA----

    elif "vaciar papelera" in comando or "limpiar papelera" in comando:
        hablar("Vaciando la papelera de reciclaje, señor.")
        os.system('PowerShell -Command "Clear-RecycleBin -Force"')

    
    elif "abrir google" in comando:
        hablar("Abriendo Google")
        webbrowser.open("https://www.google.com")

    elif "abrir descargas" in comando:
        hablar("Abriendo tu carpeta de descargas")
        os.startfile(os.path.expanduser("~/Downloads"))

#------- COMANDO PARA REPRODUCIR MUSICA-------

    elif "reproducir música" in comando or "abrir mi música" in comando:
        hablar("Abriendo música")
        ruta = os.path.expanduser("~/Adoraciones")
        archivos = os.listdir(ruta)
        if archivos:
            os.startfile(os.path.join(ruta, archivos[0]))
            time.sleep(3)
            pyautogui.press('enter')
        else:
            hablar("No encontré música en tu carpeta")

    elif "pausar música" in comando or "pausa" in comando:
        hablar("Pausando música")
        pyautogui.hotkey('ctrl', 'p')

    elif "reanudar música" in comando or "continuar música" in comando:
        hablar("Reanudando música")
        pyautogui.hotkey('ctrl', 'p')

    elif "siguiente canción" in comando or "siguiente" in comando:
        hablar("Siguiente canción")
        pyautogui.hotkey('ctrl', 'f')

    elif "canción anterior" in comando or "anterior" in comando:
        hablar("Canción anterior")
        pyautogui.hotkey('ctrl', 'b')

    elif "qué hora es" in comando or "dime la hora" in comando:
        hora = datetime.datetime.now().strftime("%H:%M")
        hablar(f"Son las {hora}")

    elif "qué día es hoy" in comando:
        fecha = datetime.datetime.now().strftime("%d de %B del %Y")
        hablar(f"Hoy es {fecha}")

    elif "abrir visual studio code" in comando:
        hablar("Abriendo Visual Studio Code")
        subprocess.Popen(["code"])

    elif "cómo estás" in comando:
        hablar("Estoy operativo y listo para ayudarte")
        
    elif "se tenía que decir y se dijo" in comando:
        hablar("Señor, hombres y mujeres somos iguales en dignidad, derechos y capacidad humana, sin embargo existen diferencias biológicas y cognitivas naturales que nos hacen complementarios; los hombres suelen tener mayor fuerza física promedio, mientras que las mujeres poseen mayor resiliencia fisiológica y habilidades sociales más desarrolladas, pero las diferencias no determinan el valor de una persona; cada individuo, hombre o mujer, tiene talentos únicos que no dependen del género sino de su carácter, educación y esfuerzo personal.")
        
    elif "cuéntame algo" in comando or "motivame" in comando:
        responder_frase_motivadora()
        
    elif "detente" in comando or "silencio" in comando or "ya jarvis" in comando:
        hablar("Deteniéndome, señor.")
        return


    elif "gracias" in comando:
        hablar("Para servirle, señor.")

#------COMANDO PARA ESCRIBIR-----
 
    elif "escribir" in comando:
        texto = comando.replace("escribir", "").strip()

        if " y presiona enter" in texto:
            texto = texto.replace(" y presiona enter", "").strip()
            hablar(f"Escribiendo: {texto} y pulsando Enter")
            pyautogui.write(texto)
            pyautogui.press("enter")

        elif " y haz doble clic" in texto:
            texto = texto.replace(" y haz doble clic", "").strip()
            hablar(f"Escribiendo: {texto} y haciendo doble clic")
            pyautogui.write(texto)
            pyautogui.doubleClick()

        elif " y clic derecho" in texto:
            texto = texto.replace(" y clic derecho", "").strip()
            hablar(f"Escribiendo: {texto} y haciendo clic derecho")
            pyautogui.write(texto)
            pyautogui.rightClick()

        elif " y haz clic" in texto or " y clic" in texto:
            texto = texto.replace(" y haz clic", "").replace(" y clic", "").strip()
            hablar(f"Escribiendo: {texto} y haciendo clic")
            pyautogui.write(texto)
            pyautogui.click()

        elif texto:
            hablar(f"Escribiendo: {texto}")
            pyautogui.write(texto)

        else:
            hablar("¿Qué desea que escriba, señor?")

#------- COMANDO PARA HACER CLICK----

    elif "clic en" in comando:
        nombre_img = comando.replace("clic en", "").strip()
        if not nombre_img.endswith(".png"):
            nombre_img += ".png"
        try:
            hablar(f"Buscando {nombre_img} en pantalla")
            ubicacion = pyautogui.locateCenterOnScreen(nombre_img, confidence=0.8)
            if ubicacion:
                pyautogui.moveTo(ubicacion.x, ubicacion.y, duration=0.5)
                pyautogui.click()
                hablar("Clic realizado en la imagen")
            else:
                hablar("No pude encontrar la imagen en pantalla, señor.")
        except:
            hablar("Hubo un error procesando la imagen, señor.")
    
        # ⭐ MODO DICTADO LARGO ⭐
    elif "dictado" in comando or "hablar largo" in comando:
        hablar("Entendido señor. Iniciando modo dictado largo.")
        mensaje_largo = escuchar_comando_largo()
        if mensaje_largo:
            hablar("Procesando su mensaje largo, señor.")
            respuesta = responder_con_ollama(mensaje_largo)
            hablar(respuesta)
        return
    
        
    elif "dile a" in comando and "que" in comando:

        contacto, mensaje = interpretar_whatsapp(comando)

        if contacto and mensaje:

            hablar(f"Enviando mensaje a {contacto}")

            os.system("start whatsapp:")
            time.sleep(6)

            pyautogui.hotkey("ctrl","k")
            time.sleep(1)

            pyautogui.write(contacto)
            time.sleep(2)

            pyautogui.press("enter")

            time.sleep(2)

            pyautogui.write(mensaje)

            pyautogui.press("enter")

            hablar("Mensaje enviado señor.")


#------COMANDO PARA SALIR-------
    
    elif "salir" in comando or "adiós" in comando:
        hablar("Hasta luego señor.")
        exit()

    else:
        hablar("un momento")
        respuesta = responder_con_ollama(comando)
        hablar(respuesta)

    
def modo_jarvis():
    hablar("Modo escucha pasiva activado, señor.")
    print("🔊 Esperando activación: diga 'Jarvis'")  # 👈 SOLO UNA VEZ

    while True:
        # ⛔ No escuchar si Jarvis habla o Ollama piensa
        if jarvis_hablando or pensando_ollama:
            time.sleep(0.1)
            continue

        # ⏱️ Evitar eco justo después de hablar
        if time.time() - ultimo_audio < 2.0:
            time.sleep(0.1)
            continue

        activador = escuchar_comando(silencioso=True)

        if not activador:
            time.sleep(0.1)
            continue

        if any(frase in activador for frase in [
            "jarvis",
            "hola jarvis",
            "oye jarvis",
            "jarvis estás ahí",
            "jarvis estas ahi"
        ]):
            hablar("Aquí estoy, señor.")

            tiempo_limite = 5
            tiempo_inicio = time.time()

            while time.time() - tiempo_inicio < tiempo_limite:
                # ⛔ tampoco escuchar mientras habla
                if jarvis_hablando or pensando_ollama:
                    time.sleep(0.1)
                    continue

                comando = escuchar_comando(silencioso=True)

                if comando:
                    ejecutar_comando(comando)
                    tiempo_inicio = time.time()

            # al terminar, vuelve a modo pasivo
            print("🔊 Esperando activación: diga 'Jarvis'")

            # <-- aquí termina el while de escucha activa (5 segundos)

        # <-- aquí termina el if que detecta "Jarvis"

    # <-- aquí termina el while True de escucha pasiva

# <-- aquí termina totalmente la función modo_jarvis

if __name__ == "__main__":
    cargar_memoria()
    jarvis_ui = InterfazJarvisAnimada()
    threading.Thread(target=procesar_voz, daemon=True).start()    
    

    def arrancar_asistente():
        hora_actual = datetime.datetime.now().hour
        if hora_actual < 12:
            saludo = "Buenos días, señor."
        elif hora_actual < 18:
            saludo = "Buenas tardes, señor."
        else:
            saludo = "Buenas noches, señor."
        hablar(f"{saludo} Jarvis listo para asistirle.")
        modo_jarvis()
    threading.Thread(target=arrancar_asistente, daemon=True).start()
    # ✅ Al final del y donde pego la funcion de traducciontodo:
    jarvis_ui.ventana.mainloop()



