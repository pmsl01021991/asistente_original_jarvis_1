import asyncio
import edge_tts
from playsound import playsound
import os

async def test():
    voz = "es-ES-AlvaroNeural"
    texto = "Hola Pablo. Esta es una prueba de voz masculina con Edge T T S."

    archivo = "test_edge.mp3"

    tts = edge_tts.Communicate(texto, voz)
    await tts.save(archivo)

    playsound(archivo)
    os.remove(archivo)

asyncio.run(test())
