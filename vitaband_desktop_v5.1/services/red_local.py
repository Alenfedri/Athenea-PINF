"""Utilidad de red para obtener la dirección IP local del equipo."""

from __future__ import annotations

import socket
from typing import Optional


def obtener_ip_local() -> Optional[str]:
    """Devuelve la IPv4 local activa del ordenador (p. ej. 192.168.1.45), o None si no hay red."""
    # Método 1: consultar qué interfaz usaría el sistema para salir a la red local/internet.
    # No envía paquetes reales (UDP), por lo que funciona incluso sin conexión a internet
    # siempre que exista una puerta de enlace o red local configurada.
    for destino in (("10.255.255.255", 1), ("192.168.255.255", 1), ("8.8.8.8", 80)):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.settimeout(0.2)
                s.connect(destino)
                ip = s.getsockname()[0]
                if ip and not ip.startswith("127."):
                    return ip
        except OSError:
            continue

    # Método 2: resolución por nombre de host local como respaldo.
    try:
        hostname = socket.gethostname()
        for info in socket.getaddrinfo(hostname, None, socket.AF_INET):
            ip = info[4][0]
            if ip and not ip.startswith("127."):
                return ip
    except OSError:
        pass

    return None


def listar_ips_locales() -> list[str]:
    """Devuelve todas las direcciones IPv4 no loopback asociadas al equipo."""
    ips: list[str] = []
    principal = obtener_ip_local()
    if principal:
        ips.append(principal)

    try:
        hostname = socket.gethostname()
        for info in socket.getaddrinfo(hostname, None, socket.AF_INET):
            ip = info[4][0]
            if ip and not ip.startswith("127.") and ip not in ips:
                ips.append(ip)
    except OSError:
        pass

    return ips


if __name__ == "__main__":
    ip = obtener_ip_local()
    if ip:
        print(f"IP local principal: {ip}")
        todas = listar_ips_locales()
        if len(todas) > 1:
            print(f"Todas las IPs detectadas: {', '.join(todas)}")
    else:
        print("No se pudo detectar ninguna IP de red local (posiblemente sin conexión).")
