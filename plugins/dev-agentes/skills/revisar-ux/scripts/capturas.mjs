// Capturas a 375, 768 y 1440 px y axe (WCAG 2.1 AA) de una o más URLs.
//
//   node capturas.mjs --salida <dir> [--anchos 375,768,1440] [--modulos <dir>] <url> [url...]
//
// Lo llama capturas.sh, que instala playwright y @axe-core/playwright en una
// carpeta de caché (--modulos) para no tocar las dependencias del proyecto.
// Escribe en --salida: <pagina>-<ancho>.png (página completa), <pagina>-<ancho>-pantalla.png
// (primera pantalla), <pagina>-<ancho>-corte-N.png (cortes de 1500 px si la página mide más
// de dos pantallas), axe.json y resumen.md.
// Exit 0 = sin violaciones serias o críticas, 1 = las hay o alguna URL no cargó, 2 = error de uso.

import { createRequire } from 'node:module';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';

const args = process.argv.slice(2);
const opts = { salida: null, anchos: [375, 768, 1440], modulos: process.cwd(), urls: [] };
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a === '--salida') opts.salida = args[++i];
  else if (a === '--anchos') opts.anchos = args[++i].split(',').map(Number);
  else if (a === '--modulos') opts.modulos = args[++i];
  else if (a.startsWith('--')) uso(`opción desconocida: ${a}`);
  else opts.urls.push(a);
}
if (!opts.salida || opts.urls.length === 0) uso('faltan --salida o URLs');
if (opts.anchos.some((n) => !Number.isInteger(n) || n < 200)) uso('--anchos: enteros ≥ 200');

function uso(msg) {
  console.error(`capturas: ${msg}\nuso: node capturas.mjs --salida <dir> [--anchos 375,768,1440] <url> [url...]`);
  process.exit(2);
}

const require = createRequire(join(resolve(opts.modulos), 'package.json'));
const { chromium } = require('playwright');
const { AxeBuilder } = require('@axe-core/playwright');

// Nombre de archivo estable por URL: ruta sin barras, o "inicio" para "/".
function nombre(url) {
  const u = new URL(url);
  if (u.protocol === 'file:') return u.pathname.split('/').pop().replace(/\.html?$/, '') || 'archivo';
  const ruta = (u.pathname + u.search).replace(/^\/+|\/+$/g, '').replace(/[^a-zA-Z0-9._-]+/g, '_');
  return ruta || 'inicio';
}

mkdirSync(opts.salida, { recursive: true });

const CORTE = 1500;
const CORTES_MAX = 10;

// Áreas táctiles (docs/16 §2), en el navegador. Devuelve un aviso por elemento:
//   control        < 44 px (botón, campo, enlace en bloque)            → ⚠️
//   enlace         enlace en línea fuera de una frase (migas, menús) que
//                  no cumple WCAG 2.5.8: < 24 px sin 24 px de espacio  → ⚠️
//   recomendacion  enlace en línea que cumple 2.5.8 pero mide < 44 px  → nota
// No cuentan: lo oculto, lo recortado o fuera de la página (un skip link hasta
// recibir foco) ni los enlaces dentro de una frase (excepción de 2.5.8).
function medirTactiles() {
  const SEL =
    'a[href], button, input:not([type=hidden]), select, textarea, summary, [role=button], [role=link], [role=checkbox], [role=radio], [role=tab], [tabindex]:not([tabindex="-1"])';
  const docW = document.documentElement.scrollWidth;
  const docH = document.documentElement.scrollHeight;
  const oculto = (el, r) => {
    if (r.width <= 1 || r.height <= 1) return true;
    if (el.checkVisibility && !el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return true;
    const x = r.left + scrollX, y = r.top + scrollY;
    if (x + r.width <= 0 || y + r.height <= 0 || x >= docW || y >= docH) return true;
    for (let p = el; p && p !== document.body; p = p.parentElement) {
      const cs = getComputedStyle(p);
      if ((cs.clip && cs.clip !== 'auto') || /inset\(50%|circle\(0/.test(cs.clipPath)) return true;
    }
    return false;
  };
  // Lo que se toca: si un campo tiene <label> (envolvente o con for), el label también cuenta.
  const medir = (el) => {
    const candidatos = [el, ...(el.labels ? [...el.labels] : [])];
    let mejor = null;
    for (const c of candidatos) {
      const r = c.getBoundingClientRect();
      if (oculto(c, r)) continue;
      if (!mejor || r.width * r.height > mejor.r.width * mejor.r.height) mejor = { el: c, r };
    }
    return mejor;
  };
  const enFrase = (a) => {
    let bloque = a.parentElement;
    while (bloque && getComputedStyle(bloque).display.startsWith('inline')) bloque = bloque.parentElement;
    if (!bloque) return false;
    let otro = bloque.textContent;
    for (const x of bloque.querySelectorAll('a')) otro = otro.replace(x.textContent, '');
    return otro.replace(/[\s/|›»>·•,.:;-]+/g, '').length >= 15;
  };
  const clave = (el) => {
    const cls = [...el.classList].slice(0, 2).map((c) => '.' + c).join('');
    const texto = (el.getAttribute('aria-label') || el.textContent || el.getAttribute('name') || el.getAttribute('placeholder') || '')
      .trim().replace(/\s+/g, ' ').slice(0, 40);
    // Contexto: la región que lo contiene (cabecera, pie, una nav con nombre), para distinguir componentes.
    const region = el.parentElement?.closest('header, footer, nav, aside, [role=navigation], [role=banner], [role=contentinfo]');
    const ctx = region ? region.tagName.toLowerCase() + (region.getAttribute('aria-label') ? `[${region.getAttribute('aria-label')}]` : '') + ' ' : '';
    return { selector: ctx + el.tagName.toLowerCase() + (el.id ? '#' + el.id : cls), texto };
  };
  const objetivos = [];
  const vistos = new Set();
  for (const el of document.querySelectorAll(SEL)) {
    const m = medir(el);
    if (!m || vistos.has(m.el)) continue;
    vistos.add(m.el);
    const enLinea = el.tagName === 'A' && getComputedStyle(el).display === 'inline';
    if (enLinea && enFrase(el)) continue;
    objetivos.push({ el: m.el, r: m.r, enLinea });
  }
  const centro = (r) => [r.left + r.width / 2, r.top + r.height / 2];
  const distARect = ([cx, cy], r) => Math.hypot(Math.max(r.left - cx, 0, cx - r.right), Math.max(r.top - cy, 0, cy - r.bottom));
  const chico24 = (o) => o.r.width < 24 || o.r.height < 24;
  // WCAG 2.5.8: un círculo de 24 px centrado en el objetivo chico no toca a otro objetivo ni a su círculo.
  const espaciado = (o) =>
    objetivos.every((p) => p === o || (chico24(p) ? Math.hypot(...centro(o.r).map((v, i) => v - centro(p.r)[i])) >= 24 : distARect(centro(o.r), p.r) >= 12));
  const avisos = [];
  for (const o of objetivos) {
    if (o.r.width >= 44 && o.r.height >= 44) continue;
    let tipo = 'control';
    if (o.enLinea) tipo = chico24(o) && !espaciado(o) ? 'enlace' : 'recomendacion';
    avisos.push({ ...clave(o.el), tipo, medida: `${Math.round(o.r.width)}×${Math.round(o.r.height)}` });
  }
  return avisos;
}
const browser = await chromium.launch();
const resultados = [];
let serias = 0;

try {
  for (const url of opts.urls) {
    for (const ancho of opts.anchos) {
      const movil = ancho < 768;
      const context = await browser.newContext({
        viewport: { width: ancho, height: movil ? 812 : ancho < 1200 ? 1024 : 900 },
        deviceScaleFactor: 1,
        isMobile: movil,
        hasTouch: movil,
        locale: 'es-MX',
        reducedMotion: 'reduce',
      });
      const page = await context.newPage();
      const archivo = `${nombre(url)}-${ancho}.png`;
      try {
        await page.goto(url, { waitUntil: 'networkidle', timeout: 30_000 });
        await page.screenshot({ path: join(opts.salida, archivo), fullPage: true });
        // La captura completa de una página larga se ve diminuta al abrirla: se guarda
        // también la primera pantalla y, si mide más de dos pantallas, cortes de 1500 px.
        const alto = page.viewportSize().height;
        await page.screenshot({ path: join(opts.salida, `${nombre(url)}-${ancho}-pantalla.png`) });
        const total = await page.evaluate(() => document.documentElement.scrollHeight);
        const cortes = [];
        if (total > alto * 2) {
          for (let y = 0, n = 1; y < total && n <= CORTES_MAX; y += CORTE, n++) {
            const c = `${nombre(url)}-${ancho}-corte-${n}.png`;
            await page.screenshot({
              path: join(opts.salida, c),
              fullPage: true,
              clip: { x: 0, y, width: ancho, height: Math.min(CORTE, total - y) },
            });
            cortes.push(c);
          }
        }
        // Desborde horizontal: el error de responsive más común.
        const desborde = await page.evaluate(
          () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
        );
        const tactiles = await page.evaluate(medirTactiles);
        const axe = await new AxeBuilder({ page })
          .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'])
          .analyze();
        const violaciones = axe.violations.map((v) => ({
          id: v.id,
          impacto: v.impact,
          descripcion: v.help,
          ayuda: v.helpUrl,
          nodos: v.nodes.slice(0, 5).map((n) => n.target.join(' ')),
          total: v.nodes.length,
        }));
        serias += violaciones.filter((v) => v.impacto === 'serious' || v.impacto === 'critical').length;
        resultados.push({ url, ancho, archivo, cortes, desborde, tactiles, violaciones });
        const avisos = tactiles.filter((t) => t.tipo !== 'recomendacion').length;
        console.log(`OK ${url} @${ancho}px → ${archivo} · axe ${violaciones.length} · desborde ${desborde}px · áreas táctiles ${avisos} · cortes ${cortes.length}`);
      } catch (e) {
        resultados.push({ url, ancho, archivo: null, error: String(e.message ?? e).split('\n')[0] });
        console.log(`ERROR ${url} @${ancho}px: ${String(e.message ?? e).split('\n')[0]}`);
      } finally {
        await context.close();
      }
    }
  }
} finally {
  await browser.close();
}

writeFileSync(join(opts.salida, 'axe.json'), JSON.stringify(resultados, null, 2));

// Resumen en Markdown, listo para pegar en el PR/MR.
const md = ['| Página | Ancho | axe (serias/total) | Desborde horizontal | Áreas táctiles |', '|---|---|---|---|---|'];
for (const r of resultados) {
  if (r.error) {
    md.push(`| ${r.url} | ${r.ancho} | ❌ ${r.error} | | |`);
    continue;
  }
  const s = r.violaciones.filter((v) => v.impacto === 'serious' || v.impacto === 'critical').length;
  const avisos = r.tactiles.filter((t) => t.tipo !== 'recomendacion').length;
  md.push(`| ${r.url} | ${r.ancho} | ${s ? '❌' : '✅'} ${s}/${r.violaciones.length} | ${r.desborde > 0 ? `❌ ${r.desborde}px` : '✅'} | ${avisos ? `⚠️ ${avisos}` : '✅'} |`);
}
const porRegla = new Map();
for (const r of resultados) for (const v of r.violaciones ?? []) {
  const k = porRegla.get(v.id) ?? { ...v, anchos: [] };
  k.anchos.push(`${nombre(r.url)}@${r.ancho}`);
  porRegla.set(v.id, k);
}
if (porRegla.size) {
  md.push('', '**Violaciones de axe**', '');
  for (const v of porRegla.values()) {
    md.push(`- \`${v.id}\` (${v.impacto}) ${v.descripcion} — ${v.anchos.join(', ')} — p. ej. \`${v.nodos[0] ?? ''}\` — ${v.ayuda}`);
  }
}
// Áreas táctiles: una línea por componente (cabecera y pie se repiten en cada página y ancho).
const capturas = resultados.filter((r) => !r.error);
const porComponente = new Map();
for (const r of capturas) for (const t of r.tactiles) {
  const k = `${t.tipo}|${t.selector}|${t.texto}`;
  const c = porComponente.get(k) ?? { ...t, medidas: new Set(), donde: [] };
  c.medidas.add(t.medida);
  c.donde.push(`${nombre(r.url)}@${r.ancho}`);
  porComponente.set(k, c);
}
const TITULOS = {
  control: 'Áreas táctiles menores a 44 px (docs/16 §2)',
  enlace: 'Enlaces en línea que no cumplen WCAG 2.5.8 (menos de 24 px y sin 24 px de espacio)',
  recomendacion: 'Enlaces en línea que cumplen 2.5.8 pero miden menos de 44 px (recomendación, no bloquea)',
};
for (const tipo of Object.keys(TITULOS)) {
  const lista = [...porComponente.values()].filter((c) => c.tipo === tipo);
  if (!lista.length) continue;
  md.push('', `**${TITULOS[tipo]}**`, '');
  for (const c of lista) {
    const donde = c.donde.length === capturas.length ? 'en todas las capturas' : c.donde.join(', ');
    md.push(`- \`${c.selector}\` «${c.texto}» ${[...c.medidas].join(', ')} — ${donde}`);
  }
}
writeFileSync(join(opts.salida, 'resumen.md'), md.join('\n') + '\n');
// Una URL que no cargó no es una violación de axe: se cuenta aparte.
const sinCargar = resultados.length - capturas.length;
const urlsSinCargar = new Set(resultados.filter((r) => r.error).map((r) => r.url)).size;
const falla = serias > 0 || sinCargar > 0;
const partes = [`${capturas.length} de ${resultados.length} capturas`];
if (sinCargar) partes.push(`${sinCargar} sin cargar (${urlsSinCargar} ${urlsSinCargar === 1 ? 'URL' : 'URLs'})`);
partes.push(`${serias} violaciones serias o críticas`);
if (!capturas.length) partes.push('¿está arriba el servidor?');
console.log(`RESULT ${falla ? 'FAIL' : 'PASS'} ${partes.join(' · ')} · ${opts.salida}`);
process.exit(falla ? 1 : 0);
