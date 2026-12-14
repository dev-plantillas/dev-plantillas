// Capturas a 375, 768 y 1440 px y axe (WCAG 2.1 AA) de una o más URLs.
//
//   node capturas.mjs --salida <dir> [--anchos 375,768,1440] [--modulos <dir>] <url> [url...]
//
// Lo llama capturas.sh, que instala playwright y @axe-core/playwright en una
// carpeta de caché (--modulos) para no tocar las dependencias del proyecto.
// Escribe en --salida: <pagina>-<ancho>.png, axe.json y resumen.md.
// Exit 0 = sin violaciones serias o críticas, 1 = las hay, 2 = error de uso.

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
        // Desborde horizontal: el error de responsive más común.
        const desborde = await page.evaluate(
          () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
        );
        // Áreas táctiles chicas (docs/16: mínimo 44 px) en elementos interactivos visibles.
        const chicas = await page.evaluate(() => {
          const sel = 'a[href], button, input:not([type=hidden]), select, textarea, [role=button], [role=link], [tabindex]:not([tabindex="-1"])';
          return [...document.querySelectorAll(sel)]
            .filter((el) => {
              const r = el.getBoundingClientRect();
              if (r.width === 0 || r.height === 0) return false;
              // Los enlaces dentro de un párrafo están exentos (WCAG 2.5.8, excepción en línea).
              if (el.tagName === 'A' && getComputedStyle(el).display === 'inline') return false;
              return r.width < 44 || r.height < 44;
            })
            .slice(0, 20)
            .map((el) => {
              const r = el.getBoundingClientRect();
              const texto = (el.getAttribute('aria-label') || el.textContent || el.getAttribute('name') || '').trim().slice(0, 40);
              return `${el.tagName.toLowerCase()} «${texto}» ${Math.round(r.width)}×${Math.round(r.height)}`;
            });
        });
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
        resultados.push({ url, ancho, archivo, desborde, chicas, violaciones });
        console.log(`OK ${url} @${ancho}px → ${archivo} · axe ${violaciones.length} · desborde ${desborde}px · táctiles chicas ${chicas.length}`);
      } catch (e) {
        resultados.push({ url, ancho, archivo: null, error: String(e.message ?? e).split('\n')[0] });
        console.log(`ERROR ${url} @${ancho}px: ${String(e.message ?? e).split('\n')[0]}`);
        serias++;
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
const md = ['| Página | Ancho | axe (serias/total) | Desborde horizontal | Áreas táctiles < 44 px |', '|---|---|---|---|---|'];
for (const r of resultados) {
  if (r.error) {
    md.push(`| ${r.url} | ${r.ancho} | ❌ ${r.error} | | |`);
    continue;
  }
  const s = r.violaciones.filter((v) => v.impacto === 'serious' || v.impacto === 'critical').length;
  md.push(`| ${r.url} | ${r.ancho} | ${s ? '❌' : '✅'} ${s}/${r.violaciones.length} | ${r.desborde > 0 ? `❌ ${r.desborde}px` : '✅'} | ${r.chicas.length ? `⚠️ ${r.chicas.length}` : '✅'} |`);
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
const chicas = resultados.filter((r) => r.chicas?.length);
if (chicas.length) {
  md.push('', '**Áreas táctiles menores a 44 px** (primeras 20 por captura)', '');
  for (const r of chicas) md.push(`- ${nombre(r.url)}@${r.ancho}: ${r.chicas.join('; ')}`);
}
writeFileSync(join(opts.salida, 'resumen.md'), md.join('\n') + '\n');
console.log(`RESULT ${serias ? 'FAIL' : 'PASS'} ${resultados.length} capturas · ${serias} violaciones serias o críticas · ${opts.salida}`);
process.exit(serias ? 1 : 0);
