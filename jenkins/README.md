# Jenkins local

La instalación usa una imagen derivada de `jenkins/jenkins:lts` con Docker CLI, Buildx y Compose. El volumen `shared-player-jenkins-home` conserva la configuración, los plugins y el historial. La interfaz escucha en el puerto 8080 de la máquina local.

## Arrancar

Desde la raíz del repositorio, en Linux con Docker y Compose instalados, ejecuta:

```bash
docker info
export DOCKER_SOCKET_GID="$(stat -c '%g' /var/run/docker.sock)"
docker compose -f jenkins/compose.yaml up -d --build
```

El contenedor usa el motor de Docker del equipo a través del socket local. Ejecuta en este Jenkins únicamente pipelines de confianza, ya que el acceso al socket permite administrar el motor de Docker del equipo.

Comprueba que Jenkins puede usar Docker y Compose. La salida de `docker version` debe mostrar `Client` y `Server`.

```bash
docker compose -f jenkins/compose.yaml exec jenkins docker version
docker compose -f jenkins/compose.yaml exec jenkins docker compose version
```

## Configurar Jenkins

Abre [Jenkins local](http://localhost:8080). Cuando aparezca la pantalla de desbloqueo, copia la contraseña inicial desde el contenedor y pégala en el asistente.

```bash
docker compose -f jenkins/compose.yaml exec jenkins \
  cat /var/jenkins_home/secrets/initialAdminPassword
```

Elige **Install suggested plugins** y crea el usuario administrador. En **Manage Jenkins → Plugins**, verifica que estén instalados **Git**, **GitHub**, **Pipeline** y **Docker Pipeline**. Guarda las credenciales del pipeline en **Manage Jenkins → Credentials** cuando configures el job.

## Detener

Ejecuta este comando desde la misma terminal donde exportaste `DOCKER_SOCKET_GID`. El volumen conserva la configuración para el próximo arranque.

```bash
docker compose -f jenkins/compose.yaml down
```

## Ejecutar el pipeline

1. En **Manage Jenkins → Credentials**, agrega una credencial **Username with password** con ID `shared-player-mongodb`. Usa credenciales dedicadas para la base de datos temporal de CI. Si el repositorio es privado, agrega también una credencial de GitHub con acceso de lectura.
2. Sube la rama `feature/jenkins-ci` a GitHub. Crea un job de tipo **Pipeline**, elige **Pipeline script from SCM → Git** y configura la URL del repositorio, la rama `*/feature/jenkins-ci` y la ruta `Jenkinsfile`.
3. Ejecuta **Build Now** una vez para cargar el Jenkinsfile y activar Poll SCM. Después haz un push a la misma rama y comprueba que Jenkins inicia un nuevo build automáticamente. La consulta está programada cada dos minutos.

El pipeline combina `docker_compose.yml` con `jenkins/pipeline.compose.yaml`. Construye las imágenes de Ktor y MongoDB y usa un proyecto de Compose aislado por build. La prueba crea un usuario, lo consulta y falla si los datos recuperados difieren. Al finalizar, Compose elimina los contenedores, la red, el volumen y las imágenes de ese build.

## Comprobar el disparo automático

Después del primer build manual, sube un commit a `feature/jenkins-ci`. Espera la siguiente consulta de Poll SCM sin pulsar **Build Now** y abre **Git Polling Log** para comprobar que Jenkins encontró el cambio. En **Console Output** del nuevo build, verifica la causa de inicio y el commit descargado. Guarda la consola y el historial como evidencia del disparo automático.
