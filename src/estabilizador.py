from collections import deque

FOTOGRAMAS_ESTABLES = 5


class Estabilizador:
    def __init__(self):
        # Crea self.historial como una deque con maxlen=FOTOGRAMAS_ESTABLES
        self.historial = deque(maxlen=FOTOGRAMAS_ESTABLES)

    def actualizar(self, nombre_gesto):
        # Añade nombre_gesto al historial (método append)
        self.historial.append(nombre_gesto)
        # Si el historial aún no está lleno, devuelve None
        if len(self.historial) < FOTOGRAMAS_ESTABLES:
            return None
        # Si todos los elementos son iguales, devuelve ese gesto
        if len(set(self.historial)) == 1:
            return self.historial[0]
        # Si no, devuelve None
        return None
