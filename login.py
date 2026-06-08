from database import get_user, create_user, update_failed_attempts
from security import log, hash_password, check_password, tarjeta_valida


def registrar():
    card = input("\nNúmero de tarjeta (16 dígitos): ").strip()
    if not tarjeta_valida(card):
        print("Número de tarjeta inválido.")
        return

    name = input("Nombre completo: ").strip()
    if len(name) < 2:
        print("Nombre demasiado corto.")
        return

    pw = input("Clave (4 dígitos): ").strip()
    if len(pw) != 4 or not pw.isdigit():
        print("La clave debe ser de 4 dígitos.")
        return

    try:
        create_user(card, name, hash_password(pw))
        log(f"Usuario '{name}' registrado.")
        print(f"Listo, {name}. Tu cuenta está activa.")
        return get_user(card)
    except Exception:
        print("Ya existe una cuenta con ese número de tarjeta.")
        return None


def iniciar_sesion():
    card = input("\nNúmero de tarjeta: ").strip()
    pw = input("Clave: ").strip()

    user = get_user(card)
    if not user:
        print("Tarjeta no encontrada.")
        log("LOGIN_FALLIDO", card, "Tarjeta no encontrada.")
        return None

    if user["blocked"]:
        print("Cuenta bloqueada.")
        log("LOGIN_BLOQUEADO", card, "Intento en cuenta bloqueada.")
        return None

    if not check_password(pw, user["password"]):
        bloqueado = update_failed_attempts(user["id"])
        if bloqueado:
            print("Cuenta bloqueada por demasiados intentos.")
        else:
            restantes = 3 - (user["failed_attempts"] + 1)
            print(f"Clave incorrecta. Te quedan {restantes} intentos.")
        log("LOGIN_FALLIDO", card, "Clave incorrecta.")
        return None

    update_failed_attempts(user["id"], reset=True)
    log("LOGIN", card, f"Sesión iniciada por '{user['name']}'.")
    print(f"\nHola, {user['name']}.")
    return user
