# Catálogo de patrones

Una ficha por patrón (`docs/18-patrones-de-diseno.md`). Se eligen de aquí las
3 referencias del `diseno.md` de un proyecto, y la rutina mensual (`docs/18`
§6) las mantiene vigentes.

| Ficha | Patrón |
|---|---|
| [hero.md](hero.md) | Hero / portada |
| [catalogo.md](catalogo.md) | Catálogo de productos |
| [ficha-de-producto.md](ficha-de-producto.md) | Ficha de producto |
| [carrito-y-checkout.md](carrito-y-checkout.md) | Carrito y checkout |
| [formularios.md](formularios.md) | Formularios |
| [panel-y-tablas.md](panel-y-tablas.md) | Panel y tablas |
| [navegacion-movil.md](navegacion-movil.md) | Navegación móvil |
| [estados-vacios-y-error.md](estados-vacios-y-error.md) | Estados vacíos y de error |
| [testimonios-y-confianza.md](testimonios-y-confianza.md) | Testimonios y confianza |
| [pie-de-pagina.md](pie-de-pagina.md) | Pie de página |

**Contenido para redes y volantes**: segunda familia en
[`redes/`](redes/README.md) (reel de producto, carrusel de menú, anuncio de
temporada, historia con llamado, portada y perfil, volante imprimible), con el
mismo formato y los tamaños y zonas seguras de cada red.

## Formato de una ficha

```markdown
# <Patrón>

## Qué resuelve
<problema, y cuándo usar cada variante (tabla variante → cuándo)>

## Referencias
| Referencia | Nivel | Variante | Qué tomar | Encontrado en | Verificado |
|---|---|---|---|---|---|
| [Nombre](https://...) | sobrio, cálido o expresivo | ... | ... | galería (enlace) o «directo» | AAAA-MM-DD |

## Antipatrones
## Cómo se arma con nuestros tokens
## Guías y CSS con soporte amplio
```

- **De 3 a 5 referencias**, sitios en producción (no conceptos ni plantillas),
  mezclando niveles. `python scripts/comprobar-referencias.py` revisa el
  formato y que cada enlace siga cargando; `--sin-red` sólo el formato.
- **Verificado** es la última fecha en que alguien abrió el sitio y vio lo que
  dice «Qué tomar». Un sitio que cambió (rediseño, campaña nueva) se vuelve a
  mirar y se actualiza la fila o se reemplaza.
- **Captura: sólo interna.** Este repo es público y las capturas son de sitios
  de terceros: no se versionan, no se publican, no se adjuntan a un PR/MR ni se
  mandan a Gemini. Para mirarlas, se toman en la máquina de quien las necesita:

  ```bash
  bash plugins/dev-agentes/skills/revisar-ux/scripts/tablero.sh \
    --salida ~/.cache/dev-agentes/patrones/hero --nuestras <capturas propias o una carpeta vacía> \
    --ref "Madie|https://madie.es" --ref "Heist|https://www.heist.co/"
  ```

  Deja la primera pantalla a 375 y 1440 px en `referencias/` y las junta en
  `tablero-375.png` y `tablero-1440.png`. La fecha del archivo es la fecha de
  la captura.
- **Antipatrones**: siempre «demasiado plano» adaptado al patrón (sin
  jerarquía, sin color de marca, sin fotografía), más los errores concretos que
  se vieron en sitios reales. Se describen sin nombrar al sitio.
- **Cómo se arma con nuestros tokens**: qué hace cada nivel con los tokens de
  `docs/16` §1 (`--vrb-*` y los alias del tema del producto). Nada de colores,
  fuentes ni radios copiados de la referencia.
