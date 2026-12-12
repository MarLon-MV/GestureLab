class Actuador:
    def __init__(self, nombre):
        # TODO 1: guarda el nombre en self.nombre
        self.nombre = nombre

    def ejecutar(self, valor):
        # TODO 2: igual que Gesto.detectar, lanza NotImplementedError
        raise NotImplementedError("Cada actuador debe implementar ejecutar()")


class ActuadorServo(Actuador):
    def __init__(self, nombre, angulo_min=0, angulo_max=180):
        # TODO 3: llama a super().__init__ con el nombre
        super().__init__(nombre)
        # TODO 4: guarda angulo_min y angulo_max
        self.angulo_min = angulo_min
        self.angulo_max = angulo_max
        # TODO 5: self.angulo empieza en angulo_min
        self.angulo = angulo_min

    def ejecutar(self, valor):
        # TODO 6: si valor es menor que angulo_min o mayor que angulo_max,
        #         lanza ValueError con un mensaje claro (en español)
        if valor < self.angulo_min or valor > self.angulo_max:
            raise ValueError(
                f"Valor {valor} fuera de rango [{self.angulo_min}, {self.angulo_max}]")
        # TODO 7: si no, guarda valor en self.angulo
        self.angulo = valor


if __name__ == "__main__":
    servo = ActuadorServo("indice")
    servo.ejecutar(90)
    print(servo.angulo)      # esperado: 90
    try:
        servo.ejecutar(200)
    except ValueError as error:
        print("Error:", error)
    print(servo.angulo)      # esperado: 90 (no cambió)
