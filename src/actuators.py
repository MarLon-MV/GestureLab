class Actuador:
    def __init__(self, nombre):
        self.nombre = nombre

    def ejecutar(self, valor):
        # Cada clase derivada debe sobrescribir este método
        raise NotImplementedError("Cada actuador debe implementar ejecutar()")


class ActuadorServo(Actuador):
    def __init__(self, nombre, angulo_min=0, angulo_max=180):
        super().__init__(nombre)
        # Límites propios de cada servo
        self.angulo_min = angulo_min
        self.angulo_max = angulo_max
        # Empieza en la posición mínima
        self.angulo = angulo_min

    def ejecutar(self, valor):
        # Rechaza los ángulos que el servo no puede alcanzar
        if valor < self.angulo_min or valor > self.angulo_max:
            raise ValueError(
                f"Valor {valor} fuera de rango [{self.angulo_min}, {self.angulo_max}]")
        # Solo se guarda si el valor es válido
        self.angulo = valor


def crear_servos(config):
    servos = {}
    for nombre, datos in config["servos"].items():
        # Un servo por cada dedo del config
        servos[nombre] = ActuadorServo(
            nombre, datos["angulo_min"], datos["angulo_max"])
    return servos


if __name__ == "__main__":
    servo = ActuadorServo("indice")
    servo.ejecutar(90)
    print(servo.angulo)      # esperado: 90
    try:
        servo.ejecutar(200)
    except ValueError as error:
        print("Error:", error)
    print(servo.angulo)      # esperado: 90 (no cambió)
