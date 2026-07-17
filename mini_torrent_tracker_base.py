import socket
import sys
import hashlib

TAM_BLOQUE = 64


def partir(ruta):
    with open(ruta, "rb") as f:
        datos = f.read()

    return [
        datos[i:i + TAM_BLOQUE]
        for i in range(0, len(datos), TAM_BLOQUE)
    ]


def cid(bloque):
    return hashlib.sha1(bloque).hexdigest()[:8]


def recibir_todo(conexion):
    datos = b""

    while True:
        parte = conexion.recv(4096)

        if not parte:
            break

        datos += parte

    return datos


def pedir(peer, mensaje):
    ip, puerto = peer.split(":")

    s = socket.socket()
    s.connect((ip, int(puerto)))

    s.sendall(mensaje.encode())

    datos = recibir_todo(s)

    s.close()

    return datos


rol = sys.argv[1]



if rol == "tracker":

    puerto = int(sys.argv[2])

    registro = set()

    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    s.bind(("0.0.0.0", puerto))
    s.listen()

    print(f"Tracker (DHT de juguete) activo en el puerto {puerto}.")


    while True:

        conexion, direccion = s.accept()

        pedido = conexion.recv(1024).decode()


        # Registrar semillas
        if pedido.startswith("ANNOUNCE "):

            puerto_semilla = pedido.split()[1]

            registro.add(
                f"{direccion[0]}:{puerto_semilla}"
            )

            conexion.sendall(b"OK")


            print(
                f"  + semilla registrada: "
                f"{direccion[0]}:{puerto_semilla}"
                f"   (total: {len(registro)})"
            )


        # Entregar lista de semillas
        elif pedido == "PEERS":

            respuesta = " ".join(registro)

            conexion.sendall(
                respuesta.encode()
            )


        conexion.close()



elif rol == "seeder":

    puerto = int(sys.argv[2])

    archivo = sys.argv[3]

    tracker = sys.argv[4]


    bloques = partir(archivo)


    # Anunciarse al tracker
    pedir(
        tracker,
        f"ANNOUNCE {puerto}"
    )


    print(
        f"Me anuncié al tracker {tracker}."
    )


    s = socket.socket()

    s.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )


    s.bind(
        ("0.0.0.0", puerto)
    )

    s.listen()


    print(
        f"Semilla activa en el puerto {puerto}: "
        f"tengo {len(bloques)} bloques de '{archivo}'."
    )


    while True:

        conexion, _ = s.accept()

        pedido = conexion.recv(1024).decode()



        if pedido == "INFO":

            manifiesto = (
                str(len(bloques))
                + " "
                + " ".join(cid(b) for b in bloques)
            )

            conexion.sendall(
                manifiesto.encode()
            )


        elif pedido.startswith("GET "):

            i = int(
                pedido.split()[1]
            )


            conexion.sendall(
                bloques[i]
            )


            print(
                f"  -> entregué bloque {i} "
                f"(cid {cid(bloques[i])})"
            )


        conexion.close()



elif rol == "descargar":

    salida = sys.argv[2]

    tracker = sys.argv[3]


    # Preguntar al tracker
    respuesta = pedir(
        tracker,
        "PEERS"
    ).decode().strip()



    peers = (
        respuesta.split()
        if respuesta
        else []
    )


    if not peers:

        print(
            "El tracker no conoce ninguna semilla."
        )

        sys.exit(1)



    print(
        f"El tracker me dio {len(peers)} semilla(s): "
        f"{peers}\n"
    )



    info = pedir(
        peers[0],
        "INFO"
    ).decode().split()


    n = int(info[0])

    hashes = info[1:]


    print(
        f"El archivo tiene {n} bloques. "
        "Descargando...\n"
    )


    bloques = []


    for i in range(n):

        peer = peers[i % len(peers)]


        bloque = pedir(
            peer,
            f"GET {i}"
        )


        valido = (
            cid(bloque)
            ==
            hashes[i]
        )


        estado = (
            "OK"
            if valido
            else "CORRUPTO!"
        )


        print(
            f"bloque {i} <- {peer} "
            f"cid {cid(bloque)} "
            f"[{estado}]"
        )


        if not valido:

            print(
                "Falló la verificación."
            )

            sys.exit(1)


        bloques.append(bloque)



    with open(
        salida,
        "wb"
    ) as f:

        f.write(
            b"".join(bloques)
        )


    print(
        f"\nArchivo reconstruido: '{salida}'"
    )

    print(
        "El descargador encontró las semillas "
        "mediante el tracker y verificó cada bloque."
    )


else:

    print(
        "Rol no válido."
    )