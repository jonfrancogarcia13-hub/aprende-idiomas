import sounddevice as sd
import scipy.io.wavfile as wav
import speech_recognition as sr
import random
import time

# ==================== PALABRAS Y CONFIGURACIÓN ====================
palabras_faciles = {
    "gato": "cat",
    "perro": "dog",
    "casa": "house",
    "libro": "book",
    "mesa": "table"
}

palabras_normales = {
    "casa": "house",
    "coche": "car",
    "árbol": "tree",
    "perro": "dog",
    "gato": "cat",
    "libro": "book",
    "teléfono": "phone",
    "mesa": "table",
    "silla": "chair",
    "ventana": "window"
}

palabras_dificiles = {
    "casa": "house",
    "coche": "car",
    "árbol": "tree",
    "perro": "dog",
    "gato": "cat",
    "libro": "book",
    "teléfono": "phone",
    "mesa": "table",
    "silla": "chair",
    "ventana": "window",
    "puerta": "door",
    "espejo": "mirror",
    "lámpara": "lamp",
    "almohada": "pillow",
    "cortina": "curtain"
}

PUNTOS_FACIL = 10
PUNTOS_NORMAL = 15
PUNTOS_DIFICIL = 25
BONUS_RACHA = 5
BONUS_VELOCIDAD = 5

# ==================== INTERFAZ Y EMOJIS ====================
def mostrar_menu():
    print("\n" + "="*50)
    print("######    ####    #######  ##   ##  ##   ##  #######  ##   ##   ####    #####     #####")
    print("  ##  ##    ##      ##   #  ###  ##  ##   ##   ##   #  ###  ##    ##      ## ##   ##   ##")
    print("  ##  ##    ##      ## #    #### ##   ## ##    ## #    #### ##    ##      ##  ##  ##   ##")
    print("  #####     ##      ####    ## ####   ## ##    ####    ## ####    ##      ##  ##  ##   ##")
    print("  ##  ##    ##      ## #    ##  ###    ###     ## #    ##  ###    ##      ##  ##  ##   ##")
    print("  ##  ##    ##      ##   #  ##   ##    ###     ##   #  ##   ##    ##      ## ##   ##   ##")
    print(" ######    ####    #######  ##   ##     #     #######  ##   ##   ####    #####     #####")
    print("="*50)
    print("📝 Reglas:")
    print("  1. Verás una palabra en ESPAÑOL")
    print("  2. Debes pronunciar su traducción en INGLÉS")
    print("  3. El programa grabará y reconocerá tu voz")
    print("  4. Se comparará con la respuesta correcta")
    print("\n⭐ Niveles de Dificultad:")
    print("  [1] 🟢 FÁCIL   - 5 palabras, +10 puntos por acierto")
    print("  [2] 🟡 NORMAL  - 10 palabras, +15 puntos por acierto")
    print("  [3] 🔴 DIFÍCIL - 15 palabras, +25 puntos por acierto")
    print("="*50 + "\n")

def mostrar_barra_carga():
    print("\n▌▌▌ Grabando... ▌▌▌")

def mostrar_resultado(correcto, puntos, racha):
    if correcto:
        print("✅ ¡CORRECTO! ¡EXCELENTE! ✨")
        print(f"   +{puntos} puntos | 🔥 Racha: {racha}")
    else:
        print("❌ INCORRECTO 😕")
        print(f"   +{puntos} puntos | 🔥 Racha: 0")

def mostrar_resumen_final(puntos_totales, correctas, totales, racha_maxima, dificultad):
    print("\n" + "="*50)
    print("🏆 RESULTADO FINAL 🏆")
    print("="*50)
    print(f"📊 Respuestas correctas: {correctas}/{totales}")
    print(f"📈 Porcentaje: {(correctas/totales)*100:.1f}%")
    print(f"⭐ Puntos totales: {puntos_totales}")
    print(f"🔥 Racha máxima: {racha_maxima} aciertos")
    print(f"🎯 Dificultad: {dificultad}")
    print("="*50 + "\n")
    
    if correctas == totales:
        print("🌟 ¡PUNTUACIÓN PERFECTA! ¡ERES UN CAMPEÓN! 🌟\n")
    elif correctas >= totales * 0.8:
        print("⭐ ¡EXCELENTE DESEMPEÑO! ¡MUY BIEN HECHO! ⭐\n")
    elif correctas >= totales * 0.6:
        print("👍 ¡BUEN TRABAJO! ¡SIGUE PRACTICANDO! 👍\n")
    else:
        print("💪 ¡SIGUE INTENTANDO! ¡TÚ PUEDES! 💪\n")

# ==================== LÓGICA DEL JUEGO ====================
def grabar_y_reconocer(duracion=5):
    sample_rate = 44100
    print("🎤 Habla ahora...")
    
    recording = sd.rec(
        int(duracion * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="int16"
    )
    sd.wait()
    
    wav.write("output.wav", sample_rate, recording)
    print("✓ Grabación completa, reconociendo...")
    
    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile("output.wav") as source:
            audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data, language="en-US")
            return text
    except sr.UnknownValueError:
        return None
    except sr.RequestError as e:
        print(f"❌ Error de red: {e}")
        return None

def jugar_ronda(palabra_es, palabra_en_correcta, dificultad, puntos_base):
    print(f"\n{'─'*50}")
    print(f"📢 Pronuncia la traducción al INGLÉS de: '{palabra_es.upper()}'")
    print(f"{'─'*50}")
    
    tiempo_inicio = time.time()
    mostrar_barra_carga()
    
    texto_reconocido = grabar_y_reconocer()
    tiempo_transcurrido = time.time() - tiempo_inicio
    
    if texto_reconocido is None:
        print(f"No se pudo entender el audio. ❌")
        return 0, False
    
    print(f"Dijiste: '{texto_reconocido}'")
    print(f"Esperado: '{palabra_en_correcta}'")
    
    # Verificar si la respuesta es correcta
    correcto = texto_reconocido.lower().strip() == palabra_en_correcta.lower().strip()
    
    puntos = 0
    if correcto:
        puntos = puntos_base
        # Bonus por velocidad (si responde en menos de 3 segundos)
        if tiempo_transcurrido < 3:
            puntos += BONUS_VELOCIDAD
            print(f"⚡ ¡Bonus velocidad! +{BONUS_VELOCIDAD} puntos")
    
    return puntos, correcto

def seleccionar_dificultad():
    print("\n" + "╔" + "═"*48 + "╗")
    print("║" + " "*15 + "ELIGE TU DIFICULTAD" + " "*15 + "║")
    print("╚" + "═"*48 + "╝")
    
    print("\n┌─ 🟢 NIVEL 1: FÁCIL")
    print("│  • 5 palabras")
    print("│  • +10 puntos por acierto")
    print("│  • Ideal para principiantes")
    print("│  • Tiempo de grabación: 5 segundos")
    print("└─────────────────────────────────────────\n")
    
    print("┌─ 🟡 NIVEL 2: NORMAL")
    print("│  • 10 palabras")
    print("│  • +15 puntos por acierto")
    print("│  • Nivel intermedio")
    print("│  • Tiempo de grabación: 5 segundos")
    print("└─────────────────────────────────────────\n")
    
    print("┌─ 🔴 NIVEL 3: DIFÍCIL")
    print("│  • 15 palabras")
    print("│  • +25 puntos por acierto")
    print("│  • Desafío máximo")
    print("│  • Tiempo de grabación: 5 segundos")
    print("└─────────────────────────────────────────\n")
    
    while True:
        try:
            opcion = input("🎮 Escribe tu opción (1/2/3): ").strip()
            if opcion == "1":
                print("\n✅ ¡Has seleccionado 🟢 FÁCIL!")
                return palabras_faciles, "🟢 FÁCIL", PUNTOS_FACIL, 5
            elif opcion == "2":
                print("\n✅ ¡Has seleccionado 🟡 NORMAL!")
                return palabras_normales, "🟡 NORMAL", PUNTOS_NORMAL, 10
            elif opcion == "3":
                print("\n✅ ¡Has seleccionado 🔴 DIFÍCIL!")
                return palabras_dificiles, "🔴 DIFÍCIL", PUNTOS_DIFICIL, 15
            else:
                print("❌ Opción inválida. Por favor, ingresa 1, 2 o 3.")
        except KeyboardInterrupt:
            print("\n👋 ¡Hasta luego!")
            exit()

def juego_principal():
    mostrar_menu()
    palabras, nivel, puntos_base, rondas_totales = seleccionar_dificultad()
    
    print(f"\n🎮 Iniciando juego en nivel {nivel}...")
    print(f"Rondas: {rondas_totales} | Puntos por acierto: {puntos_base}\n")
    
    puntos_totales = 0
    correctas = 0
    racha_actual = 0
    racha_maxima = 0
    palabras_jugadas = []
    
    for ronda in range(1, rondas_totales + 1):
        print(f"\n⏱️  RONDA {ronda}/{rondas_totales}")
        
        # Seleccionar palabra aleatoria que no se haya jugado
        palabras_disponibles = [p for p in palabras.keys() if p not in palabras_jugadas]
        if not palabras_disponibles:
            palabras_jugadas = []
            palabras_disponibles = list(palabras.keys())
        
        palabra_es = random.choice(palabras_disponibles)
        palabras_jugadas.append(palabra_es)
        palabra_en = palabras[palabra_es]
        
        # Jugar ronda
        puntos, es_correcto = jugar_ronda(palabra_es, palabra_en, nivel, puntos_base)
        
        # Actualizar estadísticas
        puntos_totales += puntos
        if es_correcto:
            correctas += 1
            racha_actual += 1
            racha_maxima = max(racha_maxima, racha_actual)
        else:
            racha_actual = 0
        
        mostrar_resultado(es_correcto, puntos, racha_actual)
        print(f"Puntos acumulados: {puntos_totales}")
        
        if ronda < rondas_totales:
            respuesta = input("¿Quieres seguir jugando? (s/n): ").lower().strip()
            if respuesta != 's':
                print("\n🔚 Fin de la partida por decisión del jugador.")
                rondas_totales = ronda
                break
            print("\nSiguiente ronda en camino... 🎯")
    
    # Mostrar resumen final
    mostrar_resumen_final(puntos_totales, correctas, rondas_totales, racha_maxima, nivel)
    
    # Opción de jugar de nuevo
    jugar_nuevamente = input("¿Deseas jugar nuevamente? (s/n): ").lower().strip()
    if jugar_nuevamente == 's':
        juego_principal()
    else:
        print("¡Gracias por jugar! 👋✨\n")

# ==================== EJECUTAR JUEGO ====================
if __name__ == "__main__":
    try:
        juego_principal()
    except KeyboardInterrupt:
        print("\n\n👋 ¡Juego interrumpido! ¡Hasta pronto!")
          
                
