# Entrega del Trabajo Práctico Integrador

## Datos del participante

- Nombre y apellido: Martin Joel Aparicio
- Curso: Introducción a Git y GitHub
- Fecha de entrega: 08/12/2026

## Enlace al repositorio

https://github.com/MartinJoelAparicio/nicle

## Enlace a la Pull Request

https://github.com/MartinJoelAparicio/nicle/pull/2

## Comandos utilizados

Durante el desarrollo del trabajo práctico se utilizaron comandos de terminal y Git para configurar el entorno, organizar los archivos, administrar versiones y publicar el proyecto en GitHub.

### 1. Configuración inicial de Git

Se verificó y configuró la identidad del usuario para registrar correctamente los commits.

- `git config --global user.name "Martin"`: configura el nombre del usuario.
- `git config --global user.email "correo@ejemplo.com"`: configura el correo electrónico asociado a los commits.
- `git config --global --list`: permite consultar la configuración global de Git.

### 2. Comandos básicos de terminal

Se utilizaron los siguientes comandos para navegar y organizar los directorios:

- `pwd`: muestra la ubicación del directorio actual.
- `ls`: muestra los archivos y carpetas del directorio.
- `cd`: permite cambiar de directorio.
- `mkdir`: permite crear directorios.
- `clear`: limpia el contenido visible de la terminal.

También se utilizó `touch` para crear archivos.

### 3. Inicialización y organización del repositorio

Se creó el repositorio local y se organizó la estructura inicial del proyecto.

- `git init`: inicializa un repositorio Git en el directorio actual.
- `git status`: muestra el estado de los archivos y los cambios del repositorio.
- `git branch -M main`: establece el nombre de la rama principal como `main`.

El comando `git status` se utilizó varias veces durante el trabajo para comprobar el estado del repositorio.

### 4. Registro de cambios y commits

Se utilizaron los siguientes comandos para registrar las modificaciones realizadas en el proyecto:

- `git add`: incorpora archivos al área de preparación (staging).
- `git add .`: prepara los cambios de todos los archivos del directorio.
- `git commit -m "mensaje"`: registra los cambios preparados en el historial del repositorio.
- `git log`: muestra el historial de commits.
- `git log --oneline`: muestra el historial de commits en formato resumido.

Durante el trabajo se realizaron más de cinco commits, utilizando mensajes descriptivos relacionados con los cambios incorporados.

### 5. Uso del área de staging y git reset

Git organiza el trabajo en tres áreas principales:

- **Working Directory:** directorio donde se encuentran los archivos y se realizan las modificaciones.
- **Staging Area:** área donde se preparan los cambios que se incluirán en el próximo commit.
- **Repository:** espacio donde Git registra los commits y conserva el historial de versiones.

Se utilizó `git reset ENTREGA.md` para comprobar cómo se puede quitar un archivo del área de preparación sin eliminar su contenido.

En esa oportunidad, el repositorio se encontraba limpio y el archivo no estaba preparado para un commit, por lo que el comando no produjo modificaciones.

### 6. Conexión con GitHub

Se creó un repositorio público en GitHub y se conectó con el repositorio local mediante los siguientes comandos:

- `git remote add origin URL_DEL_REPOSITORIO`: agrega un repositorio remoto y lo identifica con el nombre `origin`.
- `git remote -v`: muestra las direcciones de los repositorios remotos configurados.
- `git push origin main`: publica los commits de la rama principal en GitHub.
- `git push -u origin mejora-readme`: publica la rama de trabajo y establece su seguimiento remoto.

### 7. Clonación del repositorio

Se utilizó `git clone` para crear una copia local del repositorio publicado en GitHub.

- `git clone URL_DEL_REPOSITORIO`: descarga una copia del repositorio remoto, incluyendo su historial.
- `cd`: permite ingresar al directorio creado durante la clonación.
- `git status`: permite comprobar el estado de la copia clonada.

### 8. Trabajo con ramas

Se utilizaron ramas para realizar modificaciones sin trabajar directamente sobre la rama principal.

- `git branch`: muestra las ramas existentes.
- `git switch -c mejora-readme`: crea una nueva rama y cambia a ella.
- `git switch main`: permite cambiar a la rama principal.
- `git checkout main`: permite cambiar a la rama principal utilizando el comando alternativo `checkout`.

Se creó la rama `mejora-readme`, donde se realizaron modificaciones en el archivo `README.md` y se registraron mediante un commit.

### 9. Integración de cambios

Los cambios desarrollados en la rama `mejora-readme` fueron integrados en `main` mediante una Pull Request creada y fusionada desde GitHub.

El comando `git merge` permite integrar los cambios de una rama en otra. En este trabajo se utilizó la integración mediante Pull Request, por lo que la fusión se realizó desde la plataforma GitHub.

### 10. Sincronización con GitHub

Se utilizó el comando `git pull origin main` para descargar e integrar los cambios publicados en el repositorio remoto.

`git pull` permite mantener sincronizada la copia local con GitHub. Se utilizó después de fusionar la Pull Request para actualizar la rama principal local.

## Descripción del proceso

El trabajo comenzó con la creación de un repositorio local para el proyecto Nicle, un explorador de archivos para la terminal desarrollado en Python y orientado a sistemas GNU/Linux.

Se organizó la estructura del proyecto, incorporando el archivo principal, la documentación y una carpeta de recursos con capturas de pantalla.

Posteriormente, se inicializó Git, se registraron los cambios mediante commits y se conectó el repositorio local con GitHub para publicar el proyecto.

Luego se creó una rama de trabajo llamada `mejora-readme`, en la que se realizaron modificaciones en la documentación del proyecto.

Finalmente, se creó una Pull Request para proponer la integración de los cambios en la rama principal `main`. La Pull Request fue fusionada correctamente desde GitHub.

## Gestión de Issues y Pull Requests

Se creó un Issue para registrar una propuesta de mejora relacionada con la documentación del proyecto.

- **Issue #1:** Mejorar la documentación de Nicle.
- **Enlace:** https://github.com/MartinJoelAparicio/nicle/issues/1

También se creó una Pull Request desde la rama `mejora-readme` hacia la rama principal `main`.

- **Pull Request #2:** Mejorar documentación de Nicle.
- **Enlace:** https://github.com/MartinJoelAparicio/nicle/pull/2
- **Estado:** Fusionada (Merged).

## Problemas encontrados

Durante el desarrollo se presentaron algunas dificultades relacionadas con la configuración inicial de Git y la organización del repositorio.

Se corrigió un error de escritura en una opción de configuración de Git y se verificó posteriormente la identidad del usuario.

También fue necesario comprender el funcionamiento de las ramas y la integración de cambios mediante Pull Requests.

Finalmente, se comprobó que una Pull Request fusionada deja de aparecer entre las solicitudes abiertas y pasa a la sección de solicitudes cerradas, donde puede consultarse su historial.

## Reflexión final

La realización de este trabajo permitió comprender y poner en práctica los conceptos fundamentales de Git y GitHub.

Se aprendió a crear repositorios, organizar archivos, registrar modificaciones mediante commits, consultar el historial de versiones, trabajar con ramas y publicar proyectos en GitHub.

También se comprendió la importancia de utilizar Issues y Pull Requests para organizar tareas y proponer modificaciones de manera ordenada.

La experiencia permitió conocer herramientas fundamentales para administrar proyectos de software y establecer una base para futuros desarrollos.
