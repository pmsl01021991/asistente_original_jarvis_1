import asyncio
import edge_tts

async def test():
    tts = edge_tts.Communicate(
        "Hola, esta es una prueba de voz.",
        "en-US-AriaNeural"
    )
    await tts.save("test.mp3")

asyncio.run(test())



