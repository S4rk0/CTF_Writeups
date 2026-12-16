# Writeup: Obsession (DockerLabs)

## Información General
* **Plataforma:** DockerLabs
* **Máquina:** Obsession
* **Dificultad:** Muy Fácil
* **Sistema Operativo:** Linux (Ubuntu)
* **Técnicas aplicadas:** Enumeración FTP (`anonymous`), enumeración web (`gobuster`), fuerza bruta SSH (`hydra`) y escalada de privilegios vía `sudo` (`vim` / GTFOBins).

---

## 1. Reconocimiento

Comenzamos realizando un escaneo de puertos y servicios con `nmap` sobre la IP objetivo (`172.17.0.2`):

```bash
nmap -p- --open -sS --min-rate 5000 -n -Pn -sV 172.17.0.2
```

El escaneo revela tres puertos abiertos:
* **21/tcp:** `vsftpd 3.0.5`
* **22/tcp:** `OpenSSH 9.6p1 Ubuntu`
* **80/tcp:** `Apache httpd 2.4.58 ((Ubuntu))`

![Escaneo de puertos con Nmap](img/Escaneo_de_puertos.png)

---

## 2. Enumeración de Servicios (FTP y Web)

### Enumeración FTP
Comprobamos si el servidor FTP permite el inicio de sesión como `anonymous` y listamos su contenido:

```bash
ftp 172.17.0.2
```

Encontramos dos archivos de texto (`chat-gonza.txt` y `pendientes.txt`) que descargamos para analizar:

![Acceso FTP anónimo y listado de archivos](img/Acceso_a_servicio_FTP.png)

Al revisar `chat-gonza.txt`, identificamos el nombre de usuario **`russoski`** y una mención a rutas ocultas en el servidor:

![Contenido de chat-gonza.txt](img/Archivo_%28Chat_gonza%29.png)

Por su parte, `pendientes.txt` confirma que existen permisos inseguros configurados en el equipo:

![Contenido de pendientes.txt](img/Archivo_%28Pendientes%29.png)

### Enumeración Web (Fuzzing de Directorios)
Paralelamente, realizamos búsqueda de directorios y archivos en el servicio web (`http://172.17.0.2`) utilizando `gobuster`:

```bash
gobuster dir -u http://172.17.0.2 -w /usr/share/seclists/Discovery/Web-Content/DirBuster-2007_directory-list-2.3-medium.txt -x php,txt,py,html
```

Descubrimos los directorios `/backup/` e `/important/`:

![Enumeración de directorios con Gobuster](img/Escaneo_de_directorios.png)

Al inspeccionar `http://172.17.0`, confirmamos que el usuario utilizado para todos los servicios es `russoski`:

![Archivo backup.txt en el servidor web](img/Obtencion_de_credenciales.png)

---

## 3. Explotación (Acceso Inicial vía SSH)

Con el usuario `russoski` confirmado, lanzamos un ataque de fuerza bruta por diccionario contra el servicio SSH utilizando `hydra` y `rockyou.txt`:

```bash
hydra -l russoski -P /usr/share/wordlists/rockyou.txt ssh://172.17.0.2
```

Obtenemos credenciales válidas para acceder al sistema:
* **Usuario:** `russoski`
* **Contraseña:** `iloveme`

![Fuerza bruta SSH con Hydra](img/Obtencion_de_acceso_al_sys.png)

Nos conectamos por SSH a la máquina víctima:

```bash
ssh russoski@172.17.0.2
```

---

## 4. Escalada de Privilegios

Una vez dentro del sistema como `russoski`, enumeramos los permisos de `sudo` asignados al usuario:

```bash
sudo -l
```

Observamos que el usuario puede ejecutar `/usr/bin/vim` como `root` sin necesidad de contraseña (`(root) NOPASSWD: /usr/bin/vim`). Aprovechamos esta configuración (técnica documentada en *GTFOBins*) ejecutando `sudo vim` y lanzando una shell interna con `:!bash` (o `:shell`), obteniendo acceso total como **root**:

```bash
sudo vim
```

![Escalada de privilegios a root mediante sudo vim](img/Obtencion_de_acceso_root.png)

---

## 5. Mitigación y Remediación

Para asegurar un entorno real frente a los vectores explotados:
1. **Deshabilitar el acceso FTP anónimo:** Configurar `anonymous_enable=NO` en `/etc/vsftpd.conf` para evitar la exposición de archivos internos.
2. **Restringir directorios sensibles en la web:** Eliminar respaldos públicos (`/backup/`) o protegerlos mediante reglas de control de acceso en Apache (`.htaccess` / `Require all denied`).
3. **Política de contraseñas y llaves SSH:** Deshabilitar la autenticación por contraseña en SSH (`PasswordAuthentication no`) y exigir llaves SSH (`PubkeyAuthentication yes`).
4. **Principio de mínimo privilegio en `sudoers`:** Evitar otorgar permisos `NOPASSWD` sobre editores de texto o binarios capaces de invocar shells (`/usr/bin/vim`).

