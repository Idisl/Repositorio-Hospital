import re


def esSegura(contrasena):
    """
    Verifica si la contraseña cumple con:
    - Al menos 8 caracteres.
    - Al menos una letra mayúscula.
    - Al menos una letra minúscula.
    - Al menos un número.
    - Al menos un carácter especial (ej. !@#$%^&*).
    """
    # Explicación del patrón:
    # ^(?=.*[a-z]) -> Debe contener una minúscula
    # (?=.*[A-Z])  -> Debe contener una mayúscula
    # (?=.*\d)     -> Debe contener un dígito
    # (?=.*[@$!%*?&]) -> Debe contener un carácter especial
    # [A-Za-z\d@$!%*?&]{8,} -> Longitud mínima de 8
    patron = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$"

    if re.match(patron, contrasena):
        return True
    return False