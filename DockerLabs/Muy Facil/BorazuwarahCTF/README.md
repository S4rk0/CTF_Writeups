# Writeup: borazuwarahctf (DockerLabs)

## Información General
* **Plataforma:** DockerLabs
* **Máquina:** BorazuwarahCTF
* **Dificultad:** Muy Fácil
* **Sistema Operativo:** Linux (Debian)
* **Técnicas aplicadas:** Enumeración web, análisis de metadatos (ExifTool), fuerza bruta SSH (Hydra) y escalada de privilegios vía `sudo`.

---

## 1. Reconocimiento

Comenzamos realizando un escaneo de puertos y servicios con `nmap` sobre la IP objetivo (`172.17.0.2`):

```bash
nmap -p- --open -sS --min-rate 5000 -n -Pn -sV 172.17.0.2
```

El escaneo revela dos puertos abiertos:
* **22/tcp:** OpenSSH 9.2p1
* **80/tcp:** Apache httpd 2.4.59

![Escaneo de puertos con Nmap](img/Escaneo_de_puertos.png)

---

## 2. Enumeración Web y Análisis de Metadatos

Al acceder al servicio web en el puerto 80 (`http://172.17.0.2`), encontramos una imagen descargable en el sitio.

![Imagen alojada en el servidor web](img/imagen.png)

Descargamos el archivo y analizamos sus metadatos utilizando `exiftool` para buscar información oculta:

```bash
exiftool imagen.jpg
```

En los campos `Description` y `Title` encontramos una pista clave con el nombre de usuario:
* **Usuario:** `borazuwarah`
* **Password:** *(en blanco)*

![Metadatos obtenidos con ExifTool](img/Obtencion_de_credenciales_via_metadatos.png)

---

## 3. Explotación (Acceso Inicial vía SSH)

Con el usuario `borazuwarah` identificado y el puerto 22 abierto, lanzamos un ataque de fuerza bruta por diccionario contra el servicio SSH utilizando `hydra` y `rockyou.txt`:

```bash
hydra -l borazuwarah -P /usr/share/wordlists/rockyou.txt ssh://172.17.0.2
```

En pocos segundos obtenemos una contraseña válida:
* **Credenciales:** `borazuwarah : 123456`

![Fuerza bruta SSH con Hydra](img/Obtencion_de_credenciales_via_hydra.png)

Nos conectamos por SSH a la máquina víctima:

```bash
ssh borazuwarah@172.17.0.2
```

---

## 4. Escalada de Privilegios

Una vez dentro del sistema como `borazuwarah`, enumeramos los permisos de `sudo` asignados al usuario:

```bash
sudo -l
```

Observamos que el usuario puede ejecutar `/bin/bash` como `root` sin necesidad de ingresar contraseña (`NOPASSWD: /bin/bash`). Ejecutamos una shell privilegiada:

```bash
sudo bash
```

De esta forma obtenemos acceso total como **root** y comprometemos la máquina.

![Escalada de privilegios a root](img/Obtencion_de_acceso_root.png)

---

## 5. Mitigación y Remediación

Para evitar este vector de ataque en un entorno real, se recomienda:
1. **Limpieza de metadatos:** Eliminar información EXIF/XMP de cualquier archivo multimedia antes de publicarlo en servidores web.
2. **Política de contraseñas robustas:** Deshabilitar contraseñas débiles (`123456`) y priorizar la autenticación mediante llaves SSH (`PubkeyAuthentication`) desactivando el acceso por contraseña.
3. **Principio de mínimo privilegio:** Evitar asignar permisos `NOPASSWD` sobre intérpretes de comandos (`/bin/bash`, `/bin/sh`) en el archivo `/etc/sudoers`.
