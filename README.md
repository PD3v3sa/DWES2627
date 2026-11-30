# Apuntes de Laravel

Documentación navegable del módulo, lista para publicar con **GitHub Pages**.

| Tema | Página | PDF |
|---|---|---|
| El modelo de datos | `modelo-datos.html` | `pdf/modelo-datos.pdf` |
| Controladores y rutas | `controladores.html` | `pdf/controladores.pdf` |
| Seeders, Factories y Fakers | `seeders.html` | `pdf/seeders.pdf` |
| Desarrollo de un CRUD | `crud.html` | `pdf/crud.pdf` |

## Publicar en GitHub Pages

1. Crea un repositorio nuevo en GitHub (por ejemplo, `laravel-apuntes`), público.
2. Sube **el contenido de esta carpeta** a la raíz del repositorio (`index.html` debe quedar en la raíz).

   ```bash
   cd laravel-apuntes
   git init
   git add .
   git commit -m "Apuntes de Laravel"
   git branch -M main
   git remote add origin https://github.com/TU_USUARIO/laravel-apuntes.git
   git push -u origin main
   ```

3. En GitHub: **Settings → Pages → Build and deployment**. En *Source* elige **Deploy from a branch**, rama `main` y carpeta `/ (root)`. Guarda.
4. Espera uno o dos minutos. La web estará en:

   `https://TU_USUARIO.github.io/laravel-apuntes/`

## Estructura

```text
index.html              Página de inicio con los temas
modelo-datos.html       Un archivo HTML por tema
controladores.html
seeders.html
crud.html
404.html                Página de error
assets/style.css        Estilos compartidos por todas las páginas
assets/app.js           Índice lateral, buscador, copiar código y tema claro/oscuro
pdf/                    Versión en PDF de cada tema
.nojekyll               Indica a GitHub que sirva los archivos tal cual
```

## Notas

- Todos los enlaces son **relativos**, así que la web funciona igual en la dirección de un repositorio (`usuario.github.io/repo/`) que en un dominio propio.
- Los estilos y scripts están en `assets/`: un cambio en `style.css` afecta a todos los temas.
- Se cargan las tipografías de Google Fonts; si no están disponibles, el navegador usa fuentes del sistema.
- El tema claro u oscuro se recuerda en el navegador de cada visitante.
