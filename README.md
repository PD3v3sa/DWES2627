# Apuntes de Laravel (Zensical)

Proyecto de documentación educativa escrito en **Markdown** y publicado como web estática con **Zensical** y GitHub Pages.

Los apuntes originales y sus PDF se conservan. La web incluye navegación por temas, búsqueda, bloques de código, avisos y diseño adaptable.

| Tema | Archivo | PDF |
|---|---|---|
| El modelo de datos | `docs/modelo-datos.md` | `docs/pdf/modelo-datos.pdf` |
| Controladores y rutas | `docs/controladores.md` | `docs/pdf/controladores.pdf` |
| Seeders, Factories y Fakers | `docs/seeders.md` | `docs/pdf/seeders.pdf` |
| Desarrollo de un CRUD | `docs/crud.md` | `docs/pdf/crud.pdf` |

## Requisitos

- Python 3.10 o posterior.
- Git (para subir los cambios a GitHub).

## Ver y editar en local

```bash
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows PowerShell
# .venv\\Scripts\\Activate.ps1

pip install -r requirements.txt
zensical serve
```

Abre `http://127.0.0.1:8000`. Al guardar un archivo `.md`, la vista previa se actualiza.

Para generar la web estática:

```bash
zensical build
```

El resultado se guarda en `site/`.

## Cómo editar los apuntes

- **Texto y código:** edita los archivos de `docs/`. Los bloques de código usan la sintaxis habitual, por ejemplo ` ```php `, ` ```blade ` y ` ```bash `.
- **Avisos:** se conserva la sintaxis de admonitions:

  ```markdown
  !!! warning "Título del aviso"
      Contenido del aviso, con 4 espacios de sangría.
  ```

- **Añadir un tema:** crea un archivo Markdown dentro de `docs/` y añádelo a `nav` en `mkdocs.yml`.
- **Orden de los temas:** modifica la sección `nav` de `mkdocs.yml`.
- **Diseño:** los ajustes de tema y navegación están en `mkdocs.yml`; los estilos propios están en `docs/stylesheets/extra.css`.

## Generar los PDF

Los PDF existentes se conservan en `docs/pdf/`. El script `scripts/make_pdf.py` permite regenerarlos desde los Markdown. Requiere `markdown` y tener instalado `wkhtmltopdf`:

```bash
pip install markdown
python scripts/make_pdf.py
```

Cada tema debe empezar por `# Título` y contener la línea `[Descargar PDF](pdf/tema.pdf)`; el script la elimina del contenido del PDF.

## Publicar en GitHub Pages

1. Crea un repositorio en GitHub y sube el contenido de esta carpeta a la rama `main`.
2. En **Settings → Pages → Build and deployment → Source**, selecciona **GitHub Actions**.
3. El workflow `.github/workflows/docs.yml` ejecuta `zensical build` y publica el contenido de `site/` automáticamente en GitHub Pages.
4. Si quieres definir la URL canónica del sitio, descomenta `site_url` en `mkdocs.yml` y sustituye los valores por tu usuario y repositorio:

   ```yaml
   site_url: https://TU_USUARIO.github.io/NOMBRE_DEL_REPO/
   ```

Cada `git push` a `main` inicia una nueva publicación.

## Sobre la configuración de Zensical

Este proyecto conserva `mkdocs.yml` porque Zensical admite la configuración existente de MkDocs. Así se mantiene la estructura original y se cambia el comando de compilación a `zensical build`. La variante visual `modern` está activada en `theme.variant`.

Consulta la [guía oficial de migración desde MkDocs](https://zensical.org/docs/compatibility/mkdocs/migration/) y la [guía de publicación](https://zensical.org/docs/publish-your-site/).
