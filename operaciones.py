from database import update_balance, get_history, get_daily_withdrawn, get_recent_withdrawals
from security import log, LIMITE_DIARIO


def consultar_saldo(user, account):
    print(f"\nTu saldo es S/ {account['balance']:.2f}")
    log("CONSULTA_SALDO", user["card_number"], f"Saldo: S/ {account['balance']:.2f}")


def depositar(user, account):
    try:
        monto = float(input("\nCuánto quieres depositar: S/ "))
    except ValueError:
        print("Ingresa un número válido.")
        return

    if monto <= 0:
        print("El monto debe ser mayor a 0.")
        return

    update_balance(account["id"], monto)
    log("DEPOSITO", user["card_number"], f"Monto: S/ {monto:.2f}")
    print(f"Depósito de S/ {monto:.2f} realizado.")


def retirar(user, account):
    try:
        monto = float(input("\nCuánto quieres retirar: S/ "))
    except ValueError:
        print("Ingresa un número válido.")
        return

    if monto <= 0:
        print("El monto debe ser mayor a 0.")
        return

    if monto > account["balance"]:
        print(f"Saldo insuficiente. Disponible: S/ {account['balance']:.2f}")
        return

    retirado_hoy = get_daily_withdrawn(account["id"])
    if retirado_hoy + monto > LIMITE_DIARIO:
        print(f"Límite diario superado. Puedes retirar S/ {LIMITE_DIARIO - retirado_hoy:.2f} más hoy.")
        log("RETIRO_FALLIDO", user["card_number"], "Límite diario superado.")
        return

    if get_recent_withdrawals(account["id"]) >= 3:
        log("SOSPECHOSO", user["card_number"], "3 o más retiros en menos de 10 minutos.")
        print("Retiros seguidos detectados. Quedó registrado.")

    if monto >= 900:
        log("SOSPECHOSO", user["card_number"], f"Retiro de monto alto: S/ {monto:.2f}")

    update_balance(account["id"], -monto)
    log("RETIRO", user["card_number"], f"Monto: S/ {monto:.2f}")
    print(f"Retiro de S/ {monto:.2f} realizado.")


def historial(user, account):
    txs = get_history(account["id"])
    if not txs:
        print("\nAún no hay movimientos.")
        return
    print()
    for tx in txs:
        fecha = str(tx["created_at"])[:16]
        print(fecha, tx["type"], "S/", tx["amount"])
    log("HISTORIAL", user["card_number"], "Consulta de historial.")
