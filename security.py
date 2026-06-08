import logging
import bcrypt

logging.basicConfig(
    filename="seguridad_atm.log",
    level=logging.INFO,
    format="%(asctime)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    encoding="utf-8",
)

LIMITE_DIARIO = 2000.00


def log(evento, tarjeta, detalle):
    logging.info(f"{evento} - {tarjeta} - {detalle}")


def luhn_valido(tarjeta):
    digitos = [int(d) for d in tarjeta]
    for i in range(len(digitos) - 2, -1, -2):
        digitos[i] *= 2
        if digitos[i] > 9:
            digitos[i] -= 9
    return sum(digitos) % 10 == 0


def hash_password(clave):
    return bcrypt.hashpw(clave.encode(), bcrypt.gensalt()).decode()


def check_password(clave, hashed):
    return bcrypt.checkpw(clave.encode(), hashed.encode())


def tarjeta_valida(tarjeta):
    if not tarjeta.isdigit() or len(tarjeta) != 16:
        return False
    return luhn_valido(tarjeta)
