import random
import json

# Niveles de dificultad
dificultades = {
    "1": {"nombre": "Fácil", "archivo": "facil.txt", "puntos": 10, "min": 1, "max": 5},
    "2": {"nombre": "Medio", "archivo": "medio.txt", "puntos": 20, "min": 6, "max": 8},
    "3": {"nombre": "Difícil", "archivo": "dificil.txt", "puntos": 30, "min": 9, "max": 100}
}

# Dibujos del ahorcado
dibujos = [
    """
     +---+
     |   |
         |
         |
         |
    =========""",
    """
     +---+
     |   |
     O   |
         |
         |
    =========""",
    """
     +---++
     |   |
     O   |
     |   |
         |
    =========""",
    """
     +---+
     |   |
     O   |
    /|   |
         |
    =========""",
    """
     +---+
     |   |
     O   |
    /|\\  |
         |
    =========""",
    """
     +---+
     |   |
     O   |
    /|\\  |
    /    |
    =========""",
    """
     +---+
     |   |
     O   |
    /|\\  |
    / \\  |
    ========="""
]


def quitar_tildes(texto):
    #Permite que una vocal con tilde cuente como la misma letra sin tilde.
    texto = texto.lower()
    texto = texto.replace("á", "a")
    texto = texto.replace("é", "e")
    texto = texto.replace("í", "i")
    texto = texto.replace("ó", "o")
    texto = texto.replace("ú", "u")
    texto = texto.replace("ü", "u")
    texto = texto.replace("ñ", "n")
    return texto


def pedir_dificultad():
    print("\nElige la dificultad:")
    for numero in dificultades:
        nivel = dificultades[numero]
        print(numero + ". " + nivel["nombre"] + " (" + str(nivel["puntos"]) + " puntos)")

    opcion = input("Opción: ")
    while opcion not in dificultades:
        print("Opción incorrecta.")
        opcion = input("Elige 1, 2 o 3: ")

    return opcion


def cargar_palabras(archivo):
    palabras = []
    try:
        fichero = open(archivo, "r", encoding="utf-8")
        for linea in fichero:
            palabra = linea.strip().lower()
            if palabra != "":
                palabras.append(palabra)
        fichero.close()
    except FileNotFoundError:
        print("No se encuentra el archivo:", archivo)

    return palabras


def guardar_palabras(archivo, palabras):
    fichero = open(archivo, "w", encoding="utf-8")
    for palabra in palabras:
        fichero.write(palabra + "\n")
    fichero.close()


def cargar_jugadores():
    try:
        fichero = open("jugadores.json", "r", encoding="utf-8")
        jugadores = json.load(fichero)
        fichero.close()
        return jugadores
    except FileNotFoundError:
        return {}

def guardar_jugadores(jugadores):
    fichero = open("jugadores.json", "w", encoding="utf-8")
    json.dump(jugadores, fichero, indent=4, ensure_ascii=False)
    fichero.close()


def jugar_partida():
    nombre = input("Nombre del jugador: ").strip()
    while nombre == "":
        nombre = input("Escribe un nombre: ").strip()

    opcion = pedir_dificultad()
    nivel = dificultades[opcion]
    palabras = cargar_palabras(nivel["archivo"])

    # Elegimos una palabra del archivo
    palabras_validas = []
    for palabra in palabras:
        if nivel["min"] <= len(palabra) <= nivel["max"]:
            palabras_validas.append(palabra)

    if len(palabras_validas) == 0:
        print("No hay palabras para este nivel.")
        return

    palabra = random.choice(palabras_validas)
    letras_acertadas = []
    letras_falladas = []
    intentos = 6

    print("\n¡Empieza el ahorcado!")

    while intentos > 0:
        # Mostrar el dibujo
        fallos = 6 - intentos
        print(dibujos[fallos])

        # Mostrar las letras descubiertas
        palabra_oculta = ""
        for letra in palabra:
            if quitar_tildes(letra) in letras_acertadas:
                palabra_oculta += letra + " "
            else:
                palabra_oculta += "_ "

        print("\nPalabra:", palabra_oculta)
        print("Intentos restantes:", intentos)
        print("Letras falladas:", letras_falladas)

        if "_" not in palabra_oculta:
            break

        letra = input("Introduce una letra: ").strip().lower()
        while len(letra) != 1 or not letra.isalpha():
            print("Debes escribir una sola letra.")
            letra = input("Introduce una letra: ").strip().lower()

        letra = quitar_tildes(letra)

        if letra in letras_acertadas or letra in letras_falladas:
            print("Ya has probado esa letra.")
        elif letra in quitar_tildes(palabra):
            letras_acertadas.append(letra)
            print("¡Correcto!")
        else:
            letras_falladas.append(letra)
            intentos -= 1
            print("Esa letra no está.")

    # Comprobar el resultado
    if "_" not in palabra_oculta:
        print("\n¡Has ganado! La palabra era:", palabra)
        puntos = nivel["puntos"]
        gano = True
    else:
        print(dibujos[6])
        print("\nHas perdido. La palabra era:", palabra)
        puntos = 0
        gano = False

    # Guardar los datos del jugador
    jugadores = cargar_jugadores()

    if nombre not in jugadores:
        jugadores[nombre] = {"victorias": 0, "derrotas": 0, "puntos": 0}

    if gano:
        jugadores[nombre]["victorias"] += 1
        jugadores[nombre]["puntos"] += puntos
    else:
        jugadores[nombre]["derrotas"] += 1

    guardar_jugadores(jugadores)
    print("Puntos conseguidos:", puntos)
    print("Puntuación total:", jugadores[nombre]["puntos"])


def mostrar_ranking():
    jugadores = cargar_jugadores()

    if len(jugadores) == 0:
        print("Todavía no hay jugadores.")
        return

    print("\n--- RANKING ---")
    ordenados = sorted(jugadores.items(),
                       key=lambda jugador: jugador[1]["puntos"],
                       reverse=True)

    for posicion, jugador in enumerate(ordenados, start=1):
        nombre = jugador[0]
        datos = jugador[1]
        partidas = datos["victorias"] + datos["derrotas"]
        print(posicion, nombre,
              "| Partidas:", partidas,
              "| Victorias:", datos["victorias"],
              "| Derrotas:", datos["derrotas"],
              "| Puntos:", datos["puntos"])


def mostrar_estadisticas():
    jugadores = cargar_jugadores()

    partidas = 0
    victorias = 0
    derrotas = 0

    for datos in jugadores.values():
        partidas += datos["victorias"] + datos["derrotas"]
        victorias += datos["victorias"]
        derrotas += datos["derrotas"]

    if partidas == 0:
        print("Todavía no se ha jugado ninguna partida.")
    else:
        porcentaje = victorias / partidas * 100
        print("\n--- ESTADÍSTICAS ---")
        print("Partidas:", partidas)
        print("Victorias:", victorias)
        print("Derrotas:", derrotas)
        print("Porcentaje de victorias:", round(porcentaje, 1), "%")


def anadir_palabra():
    opcion = pedir_dificultad()
    nivel = dificultades[opcion]
    palabra = input("Escribe la palabra que quieres añadir: ").strip().lower()

    while not palabra.isalpha() or not (nivel["min"] <= len(palabra) <= nivel["max"]):
        print("La palabra no es válida para este nivel.")
        palabra = input("Escribe otra palabra: ").strip().lower()

    palabras = cargar_palabras(nivel["archivo"])

    if palabra in palabras:
        print("Esa palabra ya existe.")
    else:
        palabras.append(palabra)
        guardar_palabras(nivel["archivo"], palabras)
        print("Palabra añadida correctamente.")


def menu():
    opcion = ""

    while opcion != "5":
        print("\n===== EL AHORCADO =====")
        print("1. Jugar")
        print("2. Ver ranking")
        print("3. Ver estadísticas")
        print("4. Añadir palabras")
        print("5. Salir")

        opcion = input("Elige una opción: ")

        if opcion == "1":
            jugar_partida()
        elif opcion == "2":
            mostrar_ranking()
        elif opcion == "3":
            mostrar_estadisticas()
        elif opcion == "4":
            anadir_palabra()
        elif opcion == "5":
            print("¡Hasta pronto!")
        else:
            print("Opción incorrecta.")


menu()