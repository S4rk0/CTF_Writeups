# Writeup: FirstHacking (DockerLabs)

## Información General
* **Plataforma:** DockerLabs
* **Máquina:** FirstHacking
* **Dificultad:** Muy Fácil
* **Sistema Operativo:** Linux
* **Técnicas aplicadas:** Escaneo de puertos (`nmap`), explotación de backdoor en `vsFTPd 2.3.4` (`CVE-2011-2523`) y conexión a bind shell con `ncat`.

---

## 1. Reconocimiento

Comenzamos realizando un escaneo de puertos y servicios con `nmap` sobre la IP objetivo (`172.17.0.2`):

```bash
nmap -p- --open -sS --min-rate 5000 -n -Pn -sV 172.17.0.2
```

El escaneo revela un único puerto abierto ejecutando una versión vulnerable de FTP:
* **21/tcp:** `vsftpd 2.3.4`

![Escaneo de puertos con Nmap](img/Escaneo_de_puertos.png)

---

## 2. Explotación (Backdoor en vsFTPd 2.3.4)

La versión `2.3.4` de `vsFTPd` es conocida por contener una puerta trasera (`CVE-2011-2523`) que se activa al intentar iniciar sesión con un nombre de usuario que termine en la secuencia `:)` (una carita feliz), lo que abre una shell de administración en el puerto `6200`.

Nos conectamos por FTP a la máquina víctima e introducimos `hola:)` como usuario (y cualquier contraseña):

```bash
ftp 172.17.0.2
```

![Activación del backdoor en vsFTPd](img/Explotacion_de_vulnerabilidades.png)

---

## 3. Acceso y Verificación

Con el backdoor activado, nos conectamos al puerto `6200` de la máquina objetivo utilizando `ncat` y comprobamos nuestros privilegios con `whoami`:

```bash
ncat 172.17.0.2 6200
whoami
```

Obtenemos acceso directo como **root** sin necesidad de escalar privilegios adicionales.

![Acceso root mediante ncat en el puerto 6200](img/Obtencion_de_acceso_root.png)

---

## 4. Mitigación y Remediación

Para remediar esta vulnerabilidad en entornos reales:
1. **Actualización de software:** Actualizar `vsFTPd` a una versión oficial y reciente descargada desde repositorios confiables (la versión `2.3.4` comprometida fue distribuida en 2011 desde un repositorio maestro alterado).
2. **Verificación de integridad:** Comprobar siempre las firmas PGP o hashes SHA256 de los paquetes instalados antes de desplegarlos en producción.
3. **Filtrado de red (Firewall):** Restringir mediante reglas de firewall el tráfico entrante y saliente a puertos no autorizados como el `6200/tcp`.

