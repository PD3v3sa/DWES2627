# Apuntes de Laravel (MkDocs)

Proyecto de documentación en **Markdown**. Los apuntes están en `docs/` y se convierten en una web con buscador, índice lateral, modo claro/oscuro y botón de copiar en el código.

| Tema | Archivo | PDF |
|---|---|---|
| El modelo de datos | `docs/modelo-datos.md` | `docs/pdf/modelo-datos.pdf` |
| Controladores y rutas | `docs/controladores.md` | `docs/pdf/controladores.pdf` |
| Seeders, Factories y Fakers | `docs/seeders.md` | `docs/pdf/seeders.pdf` |
| Desarrollo de un CRUD | `docs/crud.md` | `docs/pdf/crud.pdf` |

## Ver y editar en local

```bash
python -m venv .venv
source .venv/bin/activate          # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
mkdocs serve
```

Abre `http://127.0.0.1:8000`. Cada vez que guardes un `.md`, la página se recarga sola.

## Cómo editar

- **Texto y código:** edita los archivos de `docs/`. Los bloques de código se escriben con la sintaxis habitual (<code>```php</code>, <code>```blade</code>, <code>```bash</code>).
- **Avisos:** usan la sintaxis de *admonitions*. Tipos disponibles: `note`, `tip`, `info`, `warning`, `danger`.

  ```markdown
  !!! warning "Título del aviso"
      Contenido del aviso, con 4 espacios de sangría.
  ```

- **Añadir un tema nuevo:** crea `docs/nombre.md` (empieza por `# Título`) y añádelo a `nav` en `mkdocs.yml`.
- **Orden de los temas:** el de la sección `nav` de `mkdocs.yml`.
- **Diseño:** colores y funciones en `mkdocs.yml` (`theme`) y estilos propios en `docs/stylesheets/extra.css`.

## Generar los PDF

Los PDF de `docs/pdf/` se generan desde los mismos `.md`. Tras editar, regénéralos con:

```bash
pip install markdown        # y tener instalado wkhtmltopdf
python scripts/make_pdf.py
```

Cada tema debe empezar con `# Título` y la línea `[Descargar PDF](pdf/tema.pdf)`; el script la quita del PDF.

## Publicar en GitHub Pages

1. Sube este proyecto a un repositorio de GitHub (rama `main`).
2. En **Settings → Pages → Build and deployment → Source**, elige **GitHub Actions**.
3. Cada `git push` a `main` ejecuta `.github/workflows/docs.yml`, que compila la web y la publica.
4. Descomenta `site_url` en `mkdocs.yml` y pon tu usuario y repositorio:
   `https://TU_USUARIO.github.io/NOMBRE_DEL_REPO/`

## Sobre Material for MkDocs y Zensical

*Material for MkDocs* dejó de recibir nuevas funciones en noviembre de 2025 y su periodo de mantenimiento terminaba el 5 de noviembre de 2026. Su equipo recomienda **Zensical** para proyectos nuevos, que lee el mismo `mkdocs.yml`. El proyecto funciona hoy tal cual con Material; para probar Zensical:

```bash
pip install zensical
zensical serve
```

Si decides migrar, el flujo de GitHub Actions cambia solo en el comando de compilación (`zensical build`).
