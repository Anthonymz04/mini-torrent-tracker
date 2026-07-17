# Mini-Torrent P2P con Tracker

## Arquitecturas de Sistemas Distribuidos

### Actividad: Mini-Torrent P2P con descubrimiento de peers mediante Tracker

---

# Integrantes

- Mateo Coveña

---

# Descripción del proyecto

Este proyecto implementa una simulación básica de una red **P2P (Peer-to-Peer)** similar al funcionamiento de sistemas como **BitTorrent**.

En una red P2P cada nodo puede actuar como cliente y servidor al mismo tiempo. Los archivos se dividen en pequeños bloques que pueden ser descargados desde diferentes nodos de la red.

En esta versión se agrega un **Tracker**, el cual funciona como un directorio de descubrimiento de peers.

El problema que se resuelve es:

> ¿Cómo puede un usuario encontrar quién tiene un archivo sin conocer previamente las direcciones de los demás nodos?

El tracker permite que las semillas se registren y que los descargadores puedan consultar qué nodos poseen el archivo.

---

# Objetivo

Implementar un sistema Mini-Torrent donde:

- Las semillas anuncian al tracker que poseen un archivo.
- El descargador consulta al tracker para encontrar semillas disponibles.
- Los archivos se descargan por bloques.
- Cada bloque se verifica mediante un hash (CID).
- El archivo final se reconstruye comprobando la integridad de los datos.

---

# Arquitectura del sistema

La comunicación funciona de la siguiente manera:

```
                 ANNOUNCE
     Seeder 1 ----------------\
                               \
                                \
                                 Tracker
                                /
                               /
     Seeder 2 ----------------/
                 ANNOUNCE


                 PEERS
     Downloader ---------------->
                    <-----------
              Lista de semillas


                 GET BLOQUES
     Downloader ----------------> Seeder
```

---

# Componentes del sistema

## 1. Tracker

El tracker funciona como un directorio de nodos.

Sus funciones son:

- Recibir registros de semillas mediante `ANNOUNCE`.
- Guardar las direcciones IP y puertos de los nodos.
- Responder consultas `PEERS`.
- Entregar la lista de semillas disponibles al descargador.

Ejemplo:

```
ANNOUNCE 6001
```

El tracker registra:

```
127.0.0.1:6001
```

---

## 2. Seeder

La semilla representa un nodo que posee el archivo completo.

Sus funciones son:

- Leer el archivo.
- Dividirlo en bloques de 64 bytes.
- Calcular un CID usando SHA-1.
- Registrarse en el tracker.
- Responder solicitudes de bloques.

Ejemplo:

```
GET 0
```

Solicita el bloque número 0 del archivo.

---

## 3. Downloader

El descargador es el nodo que desea obtener el archivo.

Sus funciones son:

- Consultar al tracker mediante `PEERS`.
- Obtener la lista de semillas disponibles.
- Solicitar los bloques.
- Verificar cada bloque usando su hash.
- Reconstruir el archivo original.

---

# Tecnologías utilizadas

- Python 3
- Sockets TCP
- Hash SHA-1
- Comunicación Cliente/Servidor
- Modelo P2P

---

# Estructura del proyecto

```
MiniTorrentTracker/

│
├── mini_torrent_tracker.py
│
├── cancion.txt
│
├── descargado.txt
│
└── README.md
```

---

# Instalación

No se requieren librerías externas.

Solo es necesario tener instalado:

```
Python 3.x
```

Verificar instalación:

```bash
python --version
```

---

# Ejecución del sistema

El sistema debe ejecutarse en cuatro terminales diferentes.

---

# Paso 1: Ejecutar Tracker

Terminal 1:

```bash
python mini_torrent_tracker.py tracker 7000
```

Resultado esperado:

```
Tracker (DHT de juguete) activo en el puerto 7000.
```

---

# Paso 2: Ejecutar Seeder 1

Terminal 2:

```bash
python mini_torrent_tracker.py seeder 6001 cancion.txt 127.0.0.1:7000
```

Resultado esperado:

```
Me anuncié al tracker 127.0.0.1:7000.

Semilla activa en el puerto 6001
```

El tracker mostrará:

```
+ semilla registrada: 127.0.0.1:6001
```

---

# Paso 3: Ejecutar Seeder 2

Terminal 3:

```bash
python mini_torrent_tracker.py seeder 6002 cancion.txt 127.0.0.1:7000
```

Resultado esperado:

```
Me anuncié al tracker 127.0.0.1:7000.

Semilla activa en el puerto 6002
```

El tracker mostrará:

```
+ semilla registrada: 127.0.0.1:6002
```

---

# Paso 4: Descargar archivo

Terminal 4:

```bash
python mini_torrent_tracker.py descargar descargado.txt 127.0.0.1:7000
```

Resultado esperado:

```
El tracker me dio 2 semilla(s)

El archivo tiene X bloques. Descargando...

bloque 0 <- 127.0.0.1:6001 cid XXXXXXXX [OK]
bloque 1 <- 127.0.0.1:6002 cid XXXXXXXX [OK]

Archivo reconstruido: 'descargado.txt'
```

---

# Funcionamiento del Hash CID

Cada bloque del archivo genera un identificador mediante SHA-1.

Ejemplo:

Archivo:

```
bloque de información
```

Genera:

```
CID: a84f91bc
```

Cuando el descargador recibe el bloque:

1. Calcula nuevamente el hash.
2. Lo compara con el CID original.
3. Si coincide, acepta el bloque.
4. Si no coincide, detecta corrupción.

Esto garantiza la integridad de los datos.

---

# Relación con BitTorrent e IPFS

## BitTorrent

BitTorrent utiliza trackers y DHT para encontrar usuarios que poseen partes de un archivo.

El usuario no necesita conocer previamente todos los nodos disponibles.

---

## IPFS

IPFS utiliza:

- CID para identificar contenido.
- Provider Records para saber qué nodos tienen determinado contenido.
- Kademlia DHT para distribuir la información.

Nuestro tracker es una versión simplificada de ese mecanismo.

---

# Preguntas de análisis

## 1. ¿Qué pasa si el tracker se cae?

Si el tracker deja de funcionar, los nuevos descargadores no podrán encontrar semillas porque dependen de él para obtener las direcciones de los peers.

Sin embargo, los nodos que ya conocen otras conexiones podrían continuar comunicándose.

Una DHT real como **Chord o Kademlia** evita este problema porque la información está distribuida entre múltiples nodos. No existe un único servidor central cuya caída detenga todo el sistema.

---

## 2. ¿En qué se parece ANNOUNCE/PEERS a los provider records de IPFS?

El mensaje `ANNOUNCE` funciona de manera similar a los provider records de IPFS.

En nuestro sistema:

- La semilla anuncia que posee un archivo.
- El tracker guarda la dirección del nodo.

En IPFS:

- Un nodo anuncia que posee un contenido identificado mediante un CID.
- La red almacena qué nodos pueden proporcionar ese contenido.

Ambos mecanismos permiten localizar recursos dentro de una red distribuida.

---

## 3. ¿Por qué el descargador ya no necesita conocer las direcciones de antemano?

Porque ahora existe un mecanismo automático de descubrimiento.

El descargador solamente necesita conocer la dirección del tracker.

El tracker responde con la lista de semillas disponibles, permitiendo encontrar los recursos sin configurar manualmente cada dirección IP.

---

# Ventajas del modelo P2P

- No depende de un único servidor para almacenar archivos.
- Permite distribuir la carga entre varios nodos.
- Los usuarios pueden compartir recursos entre ellos.
- La red puede crecer con nuevos participantes.
- Los archivos pueden descargarse desde múltiples fuentes.

---

# Limitaciones de esta implementación

Este proyecto es una simulación educativa.

Limitaciones:

- El tracker todavía es centralizado.
- No existe una DHT real.
- Los bloques no se distribuyen dinámicamente entre muchos peers.
- La selección de nodos es básica.

En sistemas reales como BitTorrent o IPFS, estos problemas se solucionan mediante algoritmos distribuidos como Kademlia.

---

# Conclusión

La implementación del Mini-Torrent con Tracker demuestra cómo los sistemas P2P solucionan el problema del descubrimiento de recursos.

El tracker permite localizar semillas sin conocer previamente sus direcciones, mientras que los hashes permiten verificar que cada bloque descargado sea correcto.

Este concepto es la base de tecnologías modernas como BitTorrent e IPFS, donde la información se distribuye entre múltiples nodos sin depender completamente de un servidor central.