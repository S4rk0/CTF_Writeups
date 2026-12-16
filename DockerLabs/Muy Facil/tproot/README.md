# Writeup: Tproot (DockerLabs)

## Información General
* **Plataforma:** DockerLabs
* **Máquina:** Tproot
* **Dificultad:** Muy Fácil
* **Sistema Operativo:** Linux
* **Técnicas aplicadas:** Escaneo de puertos (`nmap`), explotación de backdoor en `vsFTPd 2.3.4` (`CVE-2011-2523`) y acceso a bind shell con `ncat`.

---

## 1. Reconocimiento

Comenzamos realizando un escaneo de puertos y servicios con `nmap` sobre la IP objetivo (`172.17.0.2`):

```bash
nmap -p- --open -sS --min-rate 5000 -n -Pn -sV 172.17.0.2
```

El escaneo detecta el puerto **21/tcp** abierto ejecutando **vsFTPd 2.3.4**:

![Escaneo de puertos con Nmap](img/Escaneo_de_puertos.png)

---

## 2. Explotación (Backdoor en vsFTPd 2.3.4)

La versión `2.3.4` de `vsFTPd` contiene una puerta trasera (`CVE-2011-2523`) que se activa al intentar autenticarse con un usuario terminado en `:)` (carita feliz), abriendo una shell de administración en el puerto `6200/tcp`.

Nos conectamos por FTP e introducimos un usuario con `:)` al final:

```bash
ftp 172.17.0.2
```

![Explotación del backdoor en vsFTPd 2.3.4](img/Explotacion_de_vulnerabilidad.png)

---

## 3. Acceso y Verificación

Con el backdoor activado, nos conectamos al puerto `6200` mediante `ncat` y comprobamos nuestros privilegios ejecutando `whoami`, confirmando acceso directo como **root**:

```bash
ncat 172.17.0.2 6200
whoami
```

![Acceso root mediante ncat en el puerto 6200](img/Acceso_root.png)

---

## 4. Mitigación y Remediación

Para remediar esta vulnerabilidad en entornos reales:
1. **Actualización de software:** Actualizar `vsFTPd` a una versión oficial y segura descargada desde repositorios verificados.
2. **Verificación de integridad:** Validar siempre las firmas PGP o hashes SHA256 de los paquetes antes de desplegarlos en producción.
3. **Filtrado de red:** Bloquear mediante firewall el tráfico hacia puertos no autorizados como el `6200/tcp`.

