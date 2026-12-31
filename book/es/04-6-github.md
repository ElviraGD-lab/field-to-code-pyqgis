---
title: "El historial en GitHub"
---

## Dónde lo dejamos

La carpeta de la herramienta `linereach` se ha convertido en un repositorio: en su historial hay dos commits. Pero todo el historial está en una sola carpeta `.git`, en un solo ordenador. Si se estropea el disco, se pierden los archivos y el historial. Y no se lo podemos enseñar a nadie.

Los archivos y los sitios de la lección. Un nombre es nuevo, y así lo llamaremos hasta el final del libro:

| Archivo o sitio | Cómo lo llamamos | Qué es |
|---|---|---|
| `linereach` | **carpeta de la herramienta** | el repositorio en nuestro ordenador |
| `README.md` | **descripción de la herramienta** | la primera página de la carpeta de la herramienta |
| repositorio `linereach` en GitHub | **repositorio en GitHub** | nuevo: una copia del historial en el servidor de GitHub |

## Preparación: dos commits y la carpeta limpia

Abrimos VS Code y, en él, la carpeta de la herramienta (**File → Open Folder…**, `linereach`) y el terminal (**View → Terminal**). Preguntamos por el historial:

```bash
git log --oneline
```

```
53e3c98 (HEAD -> main) Add README
66d5680 Add specification, assumptions, checks, data register and settings
```

Los números de los commits son distintos en cada caso. Lo importante es que haya dos líneas y que en la primera aparezca `(HEAD -> main)`.

```bash
git status
```

```
On branch main
nothing to commit, working tree clean
```

**Si en lugar de esto sale `fatal: not a git repository`**, la carpeta todavía no es un repositorio. Primero hacemos `git init`, el archivo de exclusiones `.gitignore`, el primer commit y el commit con la descripción de la herramienta, y después volvemos aquí.

**Si `git status` muestra archivos cambiados**, primero nos ocupamos de ellos: `git diff`, y después un commit o `git restore`.

## Qué queremos saber

Queremos que el historial de la herramienta no esté guardado solo en nuestro ordenador. Para eso, el repositorio tiene una segunda copia en un servidor, y después de cada commit se le envía lo nuevo.

El servidor será GitHub. Es un sitio web en el que se guardan repositorios de git. Hoy crearemos allí un repositorio vacío, lo enlazaremos con la carpeta de la herramienta y le enviaremos el historial. Hoy no aparece código nuevo: ni en el núcleo, ni en la capa de QGIS.

La comprobación de la lección:
- `git status` dice que nuestra rama coincide con la rama de GitHub;
- en la página del repositorio, en el navegador, están los mismos archivos y los mismos números de commit que en nuestro ordenador;
- un commit nuevo llega a GitHub con una sola orden.

## Datos de partida

Hoy no hay datos nuevos. Trabajamos con la carpeta de la herramienta.

## La idea de la lección: dos repositorios y una orden

```
our computer                              GitHub

tool folder  linereach                    repository  linereach
  .git: the history                         the same history
  branch  main                              branch  main

        |------------ git push ------------>|
              sends the new commits

the name of the GitHub copy in our repository:  origin
its branch, as our git remembers it:            origin/main
```

- Hay dos repositorios, y los dos están completos: cada uno tiene todo el historial.
- En nuestro repositorio, GitHub está anotado con un nombre corto. Por costumbre, ese nombre es `origin` [2].
- `git push` envía a GitHub los commits que todavía no están allí [2].
- Nuestro git recuerda en qué commit está la rama de GitHub. Esa memoria se llama `origin/main`.

Seguimos trabajando en nuestro ordenador. GitHub recibe los commits ya hechos.

Seguimos por piezas: la cuenta, el repositorio vacío, el enlace, el primer envío y el ciclo de trabajo.

## Pieza 1. La cuenta de GitHub

Abrimos en el navegador <https://github.com> y creamos una cuenta: **Sign up**. Basta con la gratuita.

Enseguida, un ajuste sobre la dirección de correo. En cada uno de nuestros commits está anotada una dirección, y después del envío estará en GitHub. Para no mostrar el correo personal, GitHub da una dirección de servicio. Pulsamos en nuestra imagen, arriba a la derecha, después en **Settings**, en el menú lateral en **Emails**, y activamos **Keep my email addresses private** [3]. La dirección de servicio GitHub la muestra en esa misma página.

Esa dirección la anotamos en la configuración de git. Lo que va entre comillas más abajo es un modelo, no un valor listo: `name@users.noreply.github.com` se cambia por la dirección de servicio que GitHub nos ha mostrado en la página **Emails**. Primero preguntamos qué hay anotado ahora: `git config --global user.email`. Si ya es la dirección de servicio, saltamos la orden. Si es otra dirección que necesitan los demás repositorios, no tocamos la anotación general: en la carpeta de la herramienta ejecutamos la misma orden sin `--global`, y la dirección de servicio valdrá solo en este repositorio.

```bash
git config --global user.email "name@users.noreply.github.com"
```

La dirección nueva entrará en los commits siguientes. En los dos que ya están hechos quedará la anterior: un commit no se puede corregir sin cambiar su número. Si la anterior era la dirección de muestra `name@example.com`, no revela nada: esos dos commits simplemente no quedarán vinculados a nuestra cuenta. Si en cambio era una dirección personal, después del envío estará en GitHub. Mientras el repositorio sea privado, esos commits solo los vemos nosotros; conviene recordarlo antes de hacerlo público.

En la misma página **Emails** hay un ajuste vecino, **Block command line pushes that expose my email**. Cuando está activado, GitHub mira en cada envío el último commit y no acepta el envío si lleva la dirección que hemos ocultado en la cuenta [9]. A la dirección de muestra `name@example.com` este ajuste no le afecta: no es nuestra. Pero si el último commit está hecho con una dirección personal que hemos ocultado, lo desactivamos durante el primer envío. Se puede activar más adelante, cuando el último commit lleve ya la dirección de servicio.

## Pieza 2. Un repositorio vacío en GitHub

Abrimos la página para crear un repositorio: <https://github.com/new>. Se llama **Create a new repository**.

```{figure} ../images/ch04-06-new-repository.png
:alt: Página Create a new repository de GitHub: el nombre del repositorio, la visibilidad y las tres adiciones desactivadas
:width: 80%

Página **Create a new repository** de GitHub: el nombre del repositorio, la visibilidad y las tres adiciones desactivadas.
```

Rellenamos:

| Campo | Qué ponemos | Por qué |
|---|---|---|
| **Repository name** | `linereach` | el mismo nombre que la carpeta de la herramienta |
| **Choose visibility** | **Private** en lugar de **Public** | de momento, el repositorio solo lo vemos nosotros |
| **Add README** | lo dejamos en **Off** | tenemos nuestra propia descripción de la herramienta |
| **Add .gitignore** | lo dejamos en **No .gitignore** | tenemos nuestro propio archivo de exclusiones |
| **Add license** | lo dejamos en **No license** | el archivo de la licencia lo añadiremos nosotros |

Lo demás no lo tocamos, y pulsamos **Create repository**.

**Por qué el repositorio está vacío.** Si GitHub pone en él por su cuenta un README, en el servidor aparecerá un commit que nosotros no tenemos. Los historiales se separarán, y el primer envío no saldrá adelante [1].

**Por qué es privado.** En un repositorio público, cualquiera ve todos los archivos y todo el historial. Una herramienta abierta necesita un archivo de licencia: sin él se aplica el derecho de autor ordinario, y nadie puede copiar ni distribuir el código [8]. La licencia de la herramienta ya está elegida: GPL versión 2 o posterior (GPL-2.0-or-later). Pero el archivo `LICENSE` todavía no está en el repositorio, así que por ahora es privado. Se puede hacer público más adelante, en la configuración.

Después de crearlo, GitHub muestra una página con la dirección del repositorio [1]. Nos hace falta la dirección que empieza por `https://` y termina en `.git`:

```
https://github.com/<name>/linereach.git
```

En lugar de `<name>` aparece el nombre de la cuenta. Copiamos la dirección.

## Pieza 3. El enlace: `git remote add`

Primero intentamos enviar sin haber configurado nada:

```bash
git push
```

```
fatal: No configured push destination.
Either specify the URL from the command-line or configure a remote repository using

    git remote add <name> <url>

and then push using the remote name

    git push <name>
```

Git no sabe adónde enviar, y él mismo sugiere la orden. La lista de servidores que conoce está vacía:

```bash
git remote -v
```

No hay respuesta. Añadimos GitHub con el nombre `origin`. Pegamos nuestra propia dirección:

```bash
git remote add origin https://github.com/<name>/linereach.git
```

```bash
git remote -v
```

```
origin	https://github.com/<name>/linereach.git (fetch)
origin	https://github.com/<name>/linereach.git (push)
```

Hay dos líneas: la dirección de la que traer (`fetch`) y la dirección a la que enviar (`push`). En nuestro caso son iguales.

**En pocas palabras:** `git remote add` no envía nada. Solo anota en nuestro repositorio una dirección con un nombre corto.

## Pieza 4. El primer envío: `git push -u`

```bash
git push
```

```
fatal: The current branch main has no upstream branch.
To push the current branch and set the remote as upstream, use

    git push --set-upstream origin main

To have this happen automatically for branches without a tracking
upstream, see 'push.autoSetupRemote' in 'git help config'.
```

La dirección git ya la conoce. Pero no sabe con qué rama de GitHub está enlazada nuestra `main`. La primera vez hay que decirlo de forma explícita. La forma corta de `--set-upstream` es `-u`:

```bash
git push -u origin main
```

Se lee así: envía a `origin` la rama `main` y recuerda este enlace.

La primera vez, VS Code pedirá iniciar sesión en GitHub: se abrirá el navegador, confirmamos el inicio de sesión y volvemos a VS Code [4]. Si en este ordenador ya se había iniciado sesión, la ventana no aparece: así nos pasó a nosotros [6].

```
Enumerating objects: 15, done.
Counting objects: 100% (15/15), done.
Delta compression using up to 16 threads
Compressing objects: 100% (14/14), done.
Writing objects: 100% (15/15), 8.43 KiB | 8.43 MiB/s, done.
Total 15 (delta 2), reused 0 (delta 0), pack-reused 0 (from 0)
To https://github.com/<name>/linereach.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
```

Leemos las tres últimas líneas; lo demás es el recuento de los datos empaquetados:

| Línea | Qué significa |
|---|---|
| `To https://github.com/…` | adónde se ha enviado |
| `* [new branch]      main -> main` | en GitHub se ha creado la rama `main` a partir de nuestra `main` |
| `branch 'main' set up to track 'origin/main'` | el enlace ha quedado recordado: en adelante basta con `git push` |

Las cifras de las primeras líneas son distintas en cada caso [6]. Los mensajes del propio servidor git los muestra con la marca `remote:` al principio de la línea. Al enviar a GitHub, esas líneas pueden aparecer entre las demás; no es un error.

## Pieza 5. Qué ha cambiado en nuestro ordenador

```bash
git status
```

```
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
```

Ha aparecido una línea nueva: nuestra rama coincide con `origin/main`.

```bash
git log --oneline
```

```
53e3c98 (HEAD -> main, origin/main) Add README
66d5680 Add specification, assumptions, checks, data register and settings
```

Entre paréntesis hay ahora dos marcas en el mismo commit: `HEAD -> main`, donde estamos nosotros, y `origin/main`, donde está GitHub. Las dos en el último commit: las copias son iguales.

## Pieza 6. El ciclo de trabajo: commit, y después push

Hacemos un cambio de verdad. La descripción de la herramienta solo dice que la herramienta está en construcción. Añadimos qué está ya listo. Abrimos `README.md` y añadimos al final:

```markdown

## Status

The documents and the settings are ready. The code is being written: see `docs/ROADMAP.md`.
```

Guardamos y seguimos el ciclo: qué ha cambiado, en qué líneas, al área de preparación, al historial.

```bash
git status
```

```
On branch main
Your branch is up to date with 'origin/main'.

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   README.md

no changes added to commit (use "git add" and/or "git commit -a")
```

```bash
git diff
```

```
diff --git a/README.md b/README.md
index 3d43fda..0c38764 100644
--- a/README.md
+++ b/README.md
@@ -13,3 +13,7 @@ The tool is under construction. What it must do is written in `docs/SPEC.md`, an
 | `docs/DATA.md` | data register |
 | `config/distance_bands.csv` | distance bands |
 | `config/road_speeds.csv` | road speeds |
+
+## Status
+
+The documents and the settings are ready. The code is being written: see `docs/ROADMAP.md`.
```

Cuatro líneas con más y ninguna con menos: solo hemos añadido.

```bash
git add README.md
```

```bash
git commit -m "Add status to README"
```

```
[main 092d5ad] Add status to README
 1 file changed, 4 insertions(+)
```

El commit está hecho. ¿Dónde está ahora?

```bash
git status
```

```
On branch main
Your branch is ahead of 'origin/main' by 1 commit.
  (use "git push" to publish your local commits)

nothing to commit, working tree clean
```

`ahead of 'origin/main' by 1 commit`: vamos un commit por delante de GitHub. Lo mismo se ve en el historial:

```bash
git log --oneline
```

```
092d5ad (HEAD -> main) Add status to README
53e3c98 (origin/main) Add README
66d5680 Add specification, assumptions, checks, data register and settings
```

Las marcas se han separado: nosotros estamos en el commit nuevo, y GitHub, en el anterior.

**En pocas palabras:** un commit se queda en nuestro ordenador mientras no lo enviemos.

Lo enviamos, ahora ya con la orden corta:

```bash
git push
```

```
Enumerating objects: 5, done.
Counting objects: 100% (5/5), done.
Delta compression using up to 16 threads
Compressing objects: 100% (3/3), done.
Writing objects: 100% (3/3), 418 bytes | 418.00 KiB/s, done.
Total 3 (delta 2), reused 0 (delta 0), pack-reused 0 (from 0)
To https://github.com/<name>/linereach.git
   53e3c98..092d5ad  main -> main
```

La última línea: la rama de GitHub ha pasado del commit `53e3c98` al `092d5ad`.

```bash
git log --oneline
```

```
092d5ad (HEAD -> main, origin/main) Add status to README
53e3c98 Add README
66d5680 Add specification, assumptions, checks, data register and settings
```

Las marcas vuelven a estar juntas.

| | Antes de `git push` | Después de `git push` |
|---|---|---|
| `git status` | `ahead of 'origin/main' by 1 commit` | `up to date with 'origin/main'` |
| marca `origin/main` | en el commit anterior | en el nuevo, junto a `HEAD -> main` |
| commit en GitHub | no está | está |

Al ciclo de trabajo se le ha añadido un quinto paso:

| Paso | Orden | Pregunta |
|---|---|---|
| 1 | `git status` | ¿qué ha cambiado? |
| 2 | `git diff` | ¿en qué líneas? |
| 3 | `git add <file>` | ¿qué irá en la entrada? |
| 4 | `git commit -m "…"` | anotarlo, con una explicación |
| 5 | `git push` | enviarlo a GitHub |

## Comprobamos el resultado por una segunda vía

**En el navegador.** Abrimos la página del repositorio: `https://github.com/<name>/linereach`. Miramos tres cosas.

- La lista de archivos: `.gitignore`, `CHECKS.md`, `README.md` y las carpetas `config` y `docs`. El archivo `.DS_Store` no está.
- Debajo de la lista, GitHub muestra la descripción de la herramienta como una página con formato, con la tabla y el apartado nuevo **Status**.
- A la derecha, encima de la lista de archivos, figura el número de commits; en nuestro caso, `3 Commits`. Lo pulsamos y cotejamos los números con la respuesta de `git log --oneline`: los mismos tres, en el mismo orden.

En el nuestro, hoy, la lista tiene cinco filas y `3 Commits`, y junto al nombre del repositorio figura la marca **Private**.

**Un envío vacío.** Si no hay nada que enviar, git lo dice tal cual:

```bash
git push
```

```
Everything up-to-date
```

## Dato curioso

Git es un sistema distribuido: cada persona que trabaja con un repositorio no tiene solo la última instantánea de los archivos, sino todo el historial. Por eso, si el servidor se pierde, el repositorio se puede recuperar desde cualquier ordenador que tenga una copia [5]. Nuestro GitHub no es el almacén «principal», sino una segunda copia completa.

## Secretos del programador

**El commit, para nosotros; el push, para todos.** Mientras un commit no se envía, solo lo vemos nosotros. Si hacemos un commit, lo enviamos.

**`git status` también habla de GitHub.** La línea `ahead of 'origin/main'` significa que hay commits sin enviar.

**Un repositorio vacío en GitHub tiene que estar vacío de verdad.** Sin el README, el `.gitignore` ni la licencia de GitHub: si no, los historiales se separan desde el primer paso.

**Antes del primer push, `git remote -v`.** La dirección la comprobamos a la vista: el nombre de la cuenta, el nombre del repositorio y `.git` al final.

**Lo que no se puede publicar no se mete en ningún commit.** Lo enviado se queda en el historial aunque después se quite el archivo.

## Términos nuevos

| Término | Qué significa |
|---|---|
| GitHub | un sitio web en el que se guardan repositorios de git |
| remote | un remoto: una copia del repositorio en otro sitio, anotada en el nuestro con un nombre corto |
| `origin` | el nombre habitual del remoto principal |
| `git remote add` | anotar la dirección de un remoto con un nombre |
| `git remote -v` | mostrar las direcciones anotadas |
| `git push` | enviar al servidor los commits que no están allí |
| `-u` (`--set-upstream`) | recordar con qué rama del servidor está enlazada la nuestra |
| `origin/main` | dónde está la rama `main` de GitHub, según la recuerda nuestro git |
| ahead | por delante: tenemos commits que no están en el servidor |
| Private / Public | un repositorio privado solo lo vemos nosotros; uno público, todo el mundo |

## Si algo falla

**El enlace ya está anotado:**

```
error: remote origin already exists.
```

`git remote add origin` se ha ejecutado dos veces. Miramos `git remote -v`: si la dirección es correcta, no hay que hacer nada.

**La rama no se llama `main`:**

```
error: src refspec main does not match any
```

La orden de la lección envía la rama `main`, y nosotros no tenemos ninguna rama con ese nombre: se llama de otra forma, por ejemplo `master`. El nombre de nuestra rama está en la primera línea de `git status`, después de las palabras `On branch`. Ese es el que ponemos en la orden en lugar de `main`, por ejemplo `git push -u origin master`. En las respuestas de git, a partir de aquí, ese nombre aparecerá donde la lección muestra `main` y `origin/main`.

**Una errata en la dirección, o sin acceso:**

```
remote: Repository not found.
fatal: repository 'https://github.com/…/' not found
```

Cotejamos la dirección de `git remote -v` con la de la página del repositorio. En un repositorio privado llega el mismo mensaje si hemos iniciado sesión con otra cuenta.

**GitHub ha rechazado el primer envío**: un mensaje con la palabra `rejected`. Pasa si el repositorio de GitHub no se creó vacío: ya tiene un commit que nosotros no tenemos [2]. Lo más sencillo es crear un repositorio nuevo vacío y anotar su dirección.

**GitHub no ha aceptado el envío y avisa de que dejaría a la vista la dirección de correo personal.** En la página **Emails** está activado el ajuste **Block command line pushes that expose my email**, y el último commit está hecho con la dirección que hemos ocultado en la cuenta [9]. Lo desactivamos, repetimos el envío y lo volvemos a activar cuando el último commit lleve ya la dirección de servicio.

**No ha aparecido la ventana de inicio de sesión, y el terminal pide nombre y contraseña.** La contraseña de la cuenta aquí no sirve [7]. Cerramos la petición con **Ctrl+C** (en macOS también es la tecla **Control**, no **Cmd**) y no enviamos con la orden, sino desde el propio VS Code: en el panel **Source Control** abrimos el menú **More Actions** (el botón de los tres puntos) y elegimos **Push**. VS Code pedirá iniciar sesión en GitHub en el navegador y, si la rama todavía no está enlazada con la de GitHub, antes propondrá publicarla: aceptamos [4]. Si tampoco así funciona, queda la vía del terminal: cuando se pide la contraseña no se escribe la contraseña, sino un personal access token; cómo crearlo está en la documentación de GitHub [7].

## Sus datos

Cree un repositorio en GitHub para cualquier carpeta suya que ya esté bajo git. Antes del primer envío, recorra la lista de `git ls-files` y pregúntese por cada archivo: ¿se puede mostrar? Los datos obtenidos por solicitud, las contraseñas y las claves no van nunca a un repositorio, ni siquiera a uno privado. Nuestra carpeta de trabajo `linereach_lena` no se envía a GitHub.

## Tres preguntas para pensar

1. ¿En qué se diferencian `git commit` y `git push`?

:::{dropdown} Respuesta
`git commit` anota los cambios en el historial de nuestro ordenador. `git push` envía a GitHub los commits que todavía no están allí. Entre una cosa y otra, el commit solo existe en nuestro ordenador: mientras tanto, `git status` escribe `ahead of 'origin/main'`.
:::

2. ¿Qué es `origin/main`, y por qué esta marca puede quedarse atrás respecto a `HEAD -> main`?

:::{dropdown} Respuesta
`origin/main` es dónde está la rama `main` de GitHub, según lo recuerda nuestro git. Cuando hacemos un commit, nuestra rama avanza, pero en GitHub no cambia nada, y la marca se queda en el commit anterior. Después de `git push`, las dos marcas vuelven a estar en el mismo commit.
:::

3. ¿Por qué creamos el repositorio de GitHub vacío y privado?

:::{dropdown} Respuesta
Vacío, para que en el servidor no aparezca un commit que nosotros no tenemos: en ese caso los historiales se separan y el primer envío no sale adelante. Privado, porque en el repositorio todavía no está el archivo de la licencia, y un repositorio público muestra a todo el mundo todos los archivos y todo el historial.
:::

## Tres ejercicios

1. Añada al archivo de exclusiones `.gitignore` la línea `*.pyc`, haga un commit y envíelo. Antes del envío, mire qué dice `git status`.

:::{dropdown} Respuesta
Después de editarlo y guardarlo:

```bash
git add .gitignore
```

```bash
git commit -m "Ignore compiled Python files"
```

```bash
git status
```

En la segunda línea de la respuesta saldrá `Your branch is ahead of 'origin/main' by 1 commit.`

```bash
git push
```

Después del envío, `git status` vuelve a escribir `Your branch is up to date with 'origin/main'.` El asterisco del patrón `*.pyc` significa «cualquier nombre»: git no tendrá en cuenta los archivos con la extensión `.pyc`, que Python crea junto a los módulos.
:::

2. En la consola de Python de QGIS: escriba una función `minutes(distance_km, speed_kmh)` que devuelva el tiempo de viaje en minutos, y calcule 20 km a 50 km/h.

:::{dropdown} Respuesta
```python
def minutes(distance_km: float, speed_kmh: float) -> float:
    return distance_km / speed_kmh * 60
```

La definición de la función ocupa dos líneas: después de la segunda pulsamos **Enter** otra vez, en una línea vacía.

```python
minutes(20, 50)
```

```
24.0
```

La distancia dividida entre la velocidad da horas; al multiplicar por 60, minutos.
:::

3. En la consola de Python de QGIS: tenemos el diccionario `commits = {"66d5680": 8, "53e3c98": 1, "092d5ad": 1}`, con el número del commit y el número de archivos cambiados. Cuente cuántos commits han cambiado exactamente un archivo.

:::{dropdown} Respuesta
```python
commits = {"66d5680": 8, "53e3c98": 1, "092d5ad": 1}
```

```python
sum([files == 1 for files in commits.values()])
```

```
2
```

`values()` entrega los valores del diccionario. Cada valor lo comparamos con 1 y obtenemos una lista de `True` y `False`. La función `sum` la suma: `True` cuenta como 1 y `False` como 0.
:::

## Notas y fuentes

1. GitHub Docs, «Adding locally hosted code to GitHub»: un repositorio nuevo sin README, licencia ni `.gitignore`; `git remote add origin`, `git remote -v`, `git push -u origin main`. <https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github> (consultado el 13.12.2026).
2. Pro Git, «Git Basics — Working with Remotes». <https://git-scm.com/book/en/v2/Git-Basics-Working-with-Remotes> (consultado el 13.12.2026).
3. GitHub Docs, «Setting your commit email address». <https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-personal-account-on-github/managing-email-preferences/setting-your-commit-email-address> (consultado el 13.12.2026).
4. Visual Studio Code, «Working with GitHub in VS Code»: el inicio de sesión en GitHub en el navegador; «Working with repositories and remotes»: **More Actions** → **Push** en el panel **Source Control**, la publicación de una rama sin enlace. <https://code.visualstudio.com/docs/sourcecontrol/github> (consultado el 13.12.2026); <https://code.visualstudio.com/docs/sourcecontrol/repos-remotes> (consultado el 27.12.2026).
5. Pro Git, «Getting Started — About Version Control». <https://git-scm.com/book/en/v2/Getting-Started-About-Version-Control> (consultado el 13.12.2026).
6. Las órdenes y las respuestas de git las obtuvimos el 13.12.2026: git 2.50.1 (Apple Git-155), macOS, VS Code 1.139.1. En la línea `To …`, en lugar de la dirección de nuestro repositorio, se ha escrito la forma general de la dirección. La cuenta de GitHub y el inicio de sesión desde VS Code los teníamos configurados de antes; por eso los pasos de una cuenta nueva (la página **Emails**, el primer inicio de sesión desde VS Code, la petición de nombre y contraseña en el terminal) están descritos según la documentación [3], [4], [7], [9], y no los hemos recorrido con una cuenta nueva.
7. GitHub Docs, «About remote repositories»: al trabajar con una dirección HTTPS, cuando se pide la contraseña no se escribe la contraseña de la cuenta, sino un personal access token; «Managing your personal access tokens»: cómo crearlo. <https://docs.github.com/en/get-started/git-basics/about-remote-repositories> (consultado el 14.12.2026); <https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens> (consultado el 27.12.2026).
8. GitHub Docs, «Licensing a repository»: sin licencia se aplica el derecho de autor ordinario, y nadie puede copiar ni distribuir el código, ni hacer obras derivadas. <https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository> (consultado el 14.12.2026).
9. GitHub Docs, «Blocking command line pushes that expose your personal email address»: con el ajuste activado, GitHub comprueba en cada envío el último commit y no acepta el envío si la dirección de su autor es una dirección oculta de la cuenta. <https://docs.github.com/en/account-and-profile/how-tos/email-preferences/blocking-command-line-pushes-that-expose-your-personal-email-address> (consultado el 27.12.2026).
