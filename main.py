from database import init_db, get_account
from login import registrar, iniciar_sesion
from operaciones import consultar_saldo, depositar, retirar, historial


def menu_sesion(user):
    ops = {"1": consultar_saldo, "2": depositar, "3": retirar, "4": historial}
    while True:
        print("\n1. Ver saldo")
        print("2. Depositar")
        print("3. Retirar")
        print("4. Ver historial")
        print("0. Salir")
        op = input("\nQué deseas hacer: ").strip()
        if op == "0":
            print("Hasta luego.")
            break
        elif op in ops:
            try:
                account = get_account(user["id"])
                ops[op](user, account)
            except Exception:
                print("Ocurrió un error. Intenta de nuevo.")
        else:
            print("Esa opción no existe.")


def main():
    init_db()
    while True:
        print("\n1. Iniciar sesión")
        print("2. Crear cuenta")
        print("0. Salir")
        op = input("\nQué deseas hacer: ").strip()
        if op == "0":
            print("Hasta luego.")
            break
        elif op == "1":
            try:
                user = iniciar_sesion()
                if user:
                    menu_sesion(user)
            except Exception:
                print("Ocurrió un error. Intenta de nuevo.")
        elif op == "2":
            user = registrar()
            if user:
                menu_sesion(user)
        else:
            print("Esa opción no existe.")


if __name__ == "__main__":
    main()
