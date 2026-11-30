# Migración a Zensical

Se ha adaptado la configuración del proyecto para compilar y publicar con Zensical.

- Los archivos Markdown de `docs/` se han conservado.
- Los PDF originales de `docs/pdf/` se han conservado.
- Se mantiene `mkdocs.yml`, que Zensical admite durante la migración.
- `requirements.txt` instala Zensical y mantiene `markdown` para el generador de PDF.
- GitHub Actions ejecuta `zensical build` y publica `site/`.
- Se activa la variante visual `modern`.

Para probarlo localmente:

```bash
pip install -r requirements.txt
zensical serve
```

La documentación oficial confirma que Zensical puede compilar proyectos MkDocs existentes sin cambiar la estructura ni migrar obligatoriamente a `zensical.toml`:
https://zensical.org/docs/compatibility/mkdocs/migration/
