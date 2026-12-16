# Writeup: Trust (DockerLabs)

## Información General
* **Plataforma:** DockerLabs
* **Máquina:** Trust
* **Dificultad:** Muy Fácil
* **Sistema Operativo:** Linux
* **Técnicas aplicadas:** Escaneo de puertos (`nmap`), enumeración web (`gobuster`), fuerza bruta SSH (`hydra`) y escalada de privilegios vía `sudo` (`vim` / GTFOBins).

---

## 1. Reconocimiento

Comenzamos realizando un escaneo de puertos sobre la IP objetivo (`172.18.0.2`):

```bash
nmap -p- --open -sS --min-rate 5000 -n -Pn 172.18.0.2
```

El escaneo revela dos puertos abiertos:
* **22/tcp:** SSH
* **80/tcp:** HTTP

![Escaneo de puertos con Nmap](img/Escaneo_de_puertos.png)

---

## 2. Enumeración Web

Realizamos una búsqueda de directorios y archivos ocultos en el servidor web (`http://172.18.0.2`) utilizando `gobuster`:

```bash
gobuster dir -u http://172.18.0.2 -w /usr/share/seclists/Discovery/Web-Content/DirBuster-2007_directory-list-2.3-medium.txt -x js,py,txt,html,php
```

Descubrimos el archivo **`secret.php`** (Status: 200), donde encontramos una pista que apunta al nombre de usuario `mario`:

![Enumeración de directorios y archivos con Gobuster](img/Resultado_de_escaneo_de_Directorios.png)

---

## 3. Explotación (Acceso Inicial vía SSH)

Con el usuario `mario` identificado, lanzamos un ataque de fuerza bruta por diccionario contra el servicio SSH utilizando `hydra` y `rockyou.txt`:

```bash
hydra -l mario -P /usr/share/wordlists/rockyou.txt ssh://172.18.0.2
```

En pocos segundos obtenemos credenciales válidas para acceder al sistema:
* **Usuario:** `mario`
* **Contraseña:** `chocolate`

![Fuerza bruta SSH con Hydra](img/Credenciales_de_usuario.png)

Nos conectamos por SSH a la máquina víctima:

```bash
ssh mario@172.18.0.2
```

---

## 4. Escalada de Privilegios

Una vez dentro del sistema como `mario`, enumeramos los permisos de `sudo` asignados al usuario:

```bash
sudo -l
```

Observamos que el usuario puede ejecutar `/usr/bin/vim` como `root` (`(ALL) /usr/bin/vim`):

![Enumeración de permisos sudo](img/Escalada_de_privilegios.png)

Aprovechamos esta configuración (técnica documentada en *GTFOBins*) ejecutando `sudo /bin/vim` e invocando una shell interna con `:!bash`, obteniendo acceso total como **root**:

```bash
sudo /bin/vim
```

![Acceso root mediante sudo vim](img/Root.png)

---

## 5. Mitigación y Remediación

Para asegurar un servidor frente a estos vectores de ataque:
1. **Control de exposición de archivos:** Eliminar o restringir el acceso a archivos sensibles o de prueba (`secret.php`) en el servidor web.
2. **Política de contraseñas y llaves SSH:** Deshabilitar la autenticación por contraseña en SSH (`PasswordAuthentication no`) y exigir llaves SSH (`PubkeyAuthentication yes`).
3. **Principio de mínimo privilegio en `sudoers`:** Evitar otorgar permisos `sudo` sobre editores de texto o binarios capaces de ejecutar comandos del sistema (`/usr/bin/vim`).

