// Tablero de comparación (docs/18 de dev-plantillas): nuestras capturas al lado
// de las referencias del proyecto, con calificaciones de impacto visual,
// jerarquía, marca y legibilidad.
//
//   node tablero.mjs --salida <dir> --nuestras <dir> (--diseno <diseno.md> | --ref "Nombre|URL" ...)
//                    [--calificaciones <json>] [--recapturar] [--modulos <dir>]
//
// Lo llama tablero.sh, que instala playwright en una carpeta de caché (--modulos).
//
// --nuestras   carpeta de capturas.sh: toma <pagina>-375-pantalla.png y <pagina>-1440-pantalla.png.
// --diseno     diseno.md del proyecto: lee las referencias de su sección «## Referencias»
//              (- [Nombre](https://...) — patrón — qué se toma) y su `nivel_visual`.
// --ref        en lugar de --diseno, una referencia «Nombre|URL» (se puede repetir).
// --calificaciones  JSON con las notas (1 a 5) que puso quien revisa:
//              { "nuestra": {"impacto":2,"jerarquia":3,"marca":2,"legibilidad":4},
//                "referencias": {"<url>": {"impacto":5,...}}, "notas": ["..."] }
//
// Escribe en --salida:
//   referencias/<ref>-375.png, referencias/<ref>-1440.png   primera pantalla de cada referencia
//                                                          (interno: no se publica)
//   nuestras/                                               copia de nuestras capturas
//   tablero.html                                            todo junto, para abrir en el navegador
//   tablero-375.png, tablero-1440.png                       el tablero de cada ancho en una imagen,
//                                                          para mirarlo con Read (interno)
//   tablero.md                                              tabla de calificaciones para el PR/MR,
//                                                          sólo con enlaces a las referencias
// Las capturas de referencias ya tomadas se reutilizan salvo --recapturar.
// Exit 0 = completo, 1 = una referencia no cargó o faltan capturas nuestras, 2 = error de uso.

import { createRequire } from 'node:module';
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { basename, join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const ANCHOS = [375, 1440];
const ALTO = { 375: 812, 1440: 900 };
const CRITERIOS = [
  ['impacto', 'Impacto visual'],
  ['jerarquia', 'Jerarquía'],
  ['marca', 'Marca'],
  ['legibilidad', 'Legibilidad'],
];

const args = process.argv.slice(2);
const opts = { salida: null, nuestras: null, diseno: null, refs: [], calificaciones: null, recapturar: false, modulos: process.cwd() };
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a === '--salida') opts.salida = args[++i];
  else if (a === '--nuestras') opts.nuestras = args[++i];
  else if (a === '--diseno') opts.diseno = args[++i];
  else if (a === '--ref') opts.refs.push(args[++i]);
  else if (a === '--calificaciones') opts.calificaciones = args[++i];
  else if (a === '--recapturar') opts.recapturar = true;
  else if (a === '--modulos') opts.modulos = args[++i];
  else uso(`opción desconocida: ${a}`);
}
if (!opts.salida || !opts.nuestras) uso('faltan --salida o --nuestras');
if (!opts.diseno && opts.refs.length === 0) uso('faltan --diseno o --ref');

function uso(msg) {
  console.error(
    `tablero: ${msg}\nuso: node tablero.mjs --salida <dir> --nuestras <dir> (--diseno <diseno.md> | --ref "Nombre|URL" ...) [--calificaciones <json>] [--recapturar]`,
  );
  process.exit(2);
}

const esc = (s) =>
  String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const slug = (s) =>
  s
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 40) || 'referencia';

// Referencias: de la sección «## Referencias» del diseno.md (sin lo comentado) o de --ref.
let nivel = null;
let referencias = [];
if (opts.diseno) {
  if (!existsSync(opts.diseno)) uso(`no existe ${opts.diseno}`);
  const texto = readFileSync(opts.diseno, 'utf8').replace(/\r\n/g, '\n');
  nivel = (texto.match(/^nivel_visual:\s*([a-z]+)\s*$/m) || [])[1] || null;
  if (nivel === 'null') nivel = null;
  const sinComentarios = texto.replace(/<!--[\s\S]*?-->/g, '');
  const seccion = (sinComentarios.match(/^## Referencias[ \t]*\n([\s\S]*?)(?=^## |(?![\s\S]))/m) || [])[1] || '';
  for (const m of seccion.matchAll(/^\s*[-*] \[([^\]]+)\]\(((?:https?|file):\/\/[^)\s]+)\)(.*)$/gm)) {
    referencias.push({ nombre: m[1].trim(), url: m[2], nota: m[3].replace(/^\s*[—–-]\s*/, '').trim() });
  }
} else {
  for (const r of opts.refs) {
    const [nombre, url] = r.includes('|') ? r.split('|', 2) : [r, r];
    if (!/^(https?|file):\/\//.test(url)) uso(`--ref sin URL: ${r}`);
    referencias.push({ nombre: nombre.trim(), url: url.trim(), nota: '' });
  }
}
// Sin repetir la misma URL.
referencias = referencias.filter((r, i) => referencias.findIndex((o) => o.url === r.url) === i);
if (referencias.length === 0) {
  console.error('tablero: el diseño no tiene referencias en «## Referencias» (docs/18: nivel visual y 3 referencias; /ux no avanza sin ellas)');
  process.exit(2);
}
const usados = new Set();
for (const r of referencias) {
  let s = slug(r.nombre);
  while (usados.has(s)) s += '-2';
  usados.add(s);
  r.id = s;
}

// Nuestras capturas: <pagina>-<ancho>-pantalla.png de capturas.sh.
if (!existsSync(opts.nuestras)) uso(`no existe ${opts.nuestras}`);
const paginas = new Map();
for (const f of readdirSync(opts.nuestras)) {
  const m = f.match(/^(.+)-(375|1440)-pantalla\.png$/);
  if (!m) continue;
  if (!paginas.has(m[1])) paginas.set(m[1], {});
  paginas.get(m[1])[m[2]] = f;
}

let calif = { nuestra: {}, referencias: {}, notas: [] };
if (opts.calificaciones) {
  try {
    calif = { ...calif, ...JSON.parse(readFileSync(opts.calificaciones, 'utf8')) };
  } catch (e) {
    uso(`--calificaciones no es JSON válido: ${e.message}`);
  }
  for (const [k, v] of Object.entries({ nuestra: calif.nuestra, ...calif.referencias })) {
    for (const [c, n] of Object.entries(v || {})) {
      if (!CRITERIOS.some(([id]) => id === c)) uso(`--calificaciones: criterio desconocido «${c}» en ${k} (${CRITERIOS.map(([id]) => id).join(', ')})`);
      if (!Number.isInteger(n) || n < 1 || n > 5) uso(`--calificaciones: ${k}.${c} tiene que ser un entero de 1 a 5`);
    }
  }
}

const salida = resolve(opts.salida);
mkdirSync(join(salida, 'referencias'), { recursive: true });
mkdirSync(join(salida, 'nuestras'), { recursive: true });
for (const archivos of paginas.values()) {
  for (const f of Object.values(archivos)) copyFileSync(join(opts.nuestras, f), join(salida, 'nuestras', f));
}

const require = createRequire(join(resolve(opts.modulos), 'package.json'));
const { chromium } = require('playwright');
const navegador = await chromium.launch();

// Primera pantalla de cada referencia en cada ancho.
for (const r of referencias) {
  r.capturas = {};
  for (const ancho of ANCHOS) {
    const archivo = `referencias/${r.id}-${ancho}.png`;
    if (!opts.recapturar && existsSync(join(salida, archivo))) {
      r.capturas[ancho] = archivo;
      continue;
    }
    const ctx = await navegador.newContext({
      viewport: { width: ancho, height: ALTO[ancho] },
      deviceScaleFactor: 1,
      reducedMotion: 'reduce',
      isMobile: ancho < 768,
      hasTouch: ancho < 768,
    });
    const page = await ctx.newPage();
    try {
      await page.goto(r.url, { waitUntil: 'load', timeout: 45000 });
      await page.waitForTimeout(1500); // fuentes e imágenes de la primera pantalla
      await page.screenshot({ path: join(salida, archivo) });
      r.capturas[ancho] = archivo;
    } catch (e) {
      r.error = (e.message || String(e)).split('\n')[0];
    }
    await ctx.close();
  }
}

const nota = (v) => (Number.isInteger(v) ? String(v) : '—');
const promedio = (c) => {
  const ns = referencias.map((r) => calif.referencias?.[r.url]?.[c]).filter(Number.isInteger);
  return ns.length ? ns.reduce((a, b) => a + b, 0) / ns.length : null;
};
// Brecha: las referencias promedian 2 puntos o más por encima de la nuestra.
const brecha = (c) => {
  const p = promedio(c);
  const n = calif.nuestra?.[c];
  return p !== null && Number.isInteger(n) && p - n >= 2;
};
const fmt = (x) => (x === null ? '—' : x.toFixed(1).replace('.', ','));
const fecha = new Date().toISOString().slice(0, 10);

function columna(titulo, src, pie, ancho) {
  const img = src
    ? `<img src="${esc(src)}" alt="${esc(titulo)} a ${ancho} px" loading="lazy">`
    : `<div class="falta">${esc(pie || 'sin captura')}</div>`;
  return `<figure>${img}<figcaption><strong>${esc(titulo)}</strong>${pie && src ? `<br>${esc(pie)}` : ''}</figcaption></figure>`;
}

function filaAncho(ancho, pagina, archivos) {
  const nuestra = archivos?.[ancho] ? `nuestras/${archivos[ancho]}` : null;
  const cols = [columna(`Nuestra · ${pagina ?? '—'}`, nuestra, nuestra ? '' : `falta ${pagina ?? '<pagina>'}-${ancho}-pantalla.png`, ancho)];
  for (const r of referencias) cols.push(columna(r.nombre, r.capturas[ancho], r.error ? `no cargó: ${r.error}` : r.url, ancho));
  return `<div class="fila w${ancho}">${cols.join('')}</div>`;
}

function tablaCalificaciones() {
  const cab = ['Criterio', 'Nuestra', ...referencias.map((r) => esc(r.nombre)), 'Promedio refs.', ''];
  const filas = CRITERIOS.map(([c, t]) => [
    t,
    nota(calif.nuestra?.[c]),
    ...referencias.map((r) => nota(calif.referencias?.[r.url]?.[c])),
    fmt(promedio(c)),
    brecha(c) ? '⚠️ brecha' : '',
  ]);
  return `<table><thead><tr>${cab.map((x) => `<th>${x}</th>`).join('')}</tr></thead><tbody>${filas
    .map((f) => `<tr>${f.map((x) => `<td>${esc(x)}</td>`).join('')}</tr>`)
    .join('')}</tbody></table>`;
}

const ESTILO = `
  :root { color-scheme: light; font-family: system-ui, sans-serif; }
  body { margin: 24px; background: #f4f4f5; color: #18181b; }
  h1 { font-size: 22px; margin: 0 0 4px; } h2 { font-size: 18px; margin: 28px 0 8px; }
  .aviso { background: #fef3c7; border: 1px solid #d97706; padding: 8px 12px; border-radius: 6px; max-width: 900px; }
  .fila { display: grid; gap: 16px; align-items: start; margin-bottom: 16px; }
  .w375 { grid-template-columns: repeat(${referencias.length + 1}, 375px); }
  .w1440 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  figure { margin: 0; background: #fff; border: 1px solid #d4d4d8; border-radius: 6px; overflow: hidden; }
  figure:first-child { outline: 3px solid #2563eb; }
  img { display: block; width: 100%; height: auto; }
  figcaption { padding: 6px 10px; font-size: 13px; overflow-wrap: anywhere; }
  .falta { padding: 40px 12px; text-align: center; color: #a1a1aa; }
  table { border-collapse: collapse; background: #fff; } th, td { border: 1px solid #d4d4d8; padding: 6px 10px; text-align: left; }`;

function documento(cuerpo) {
  return `<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Tablero de comparación</title><style>${ESTILO}</style></head><body>${cuerpo}</body></html>`;
}

const cabecera = `<h1>Tablero de comparación · ${fecha}</h1>
<p>Nivel visual del proyecto: <strong>${esc(nivel ?? 'sin definir')}</strong> · ${referencias.length} referencias · escala 1 a 5</p>
<p class="aviso">Las capturas de las referencias son de sitios de terceros: material interno, no se publican ni se suben al PR o MR.</p>`;

const listaPaginas = paginas.size ? [...paginas.entries()] : [[null, null]];
let html = cabecera + `<h2>Calificaciones</h2>${tablaCalificaciones()}`;
if (calif.notas?.length) html += `<ul>${calif.notas.map((n) => `<li>${esc(n)}</li>`).join('')}</ul>`;
for (const [pagina, archivos] of listaPaginas) {
  for (const ancho of ANCHOS) html += `<h2>${esc(pagina ?? 'sin capturas nuestras')} · ${ancho} px</h2>${filaAncho(ancho, pagina, archivos)}`;
}
writeFileSync(join(salida, 'tablero.html'), documento(html));

// Una imagen por ancho (la primera página nuestra contra las referencias), para mirarla con Read.
const [pag0, arch0] = listaPaginas[0];
for (const ancho of ANCHOS) {
  const tmp = join(salida, `.tablero-${ancho}.html`);
  writeFileSync(tmp, documento(`<h1>${esc(pag0 ?? '—')} · ${ancho} px</h1>${filaAncho(ancho, pag0, arch0)}`));
  const ctx = await navegador.newContext({ viewport: { width: ancho === 375 ? (referencias.length + 1) * 391 + 40 : 1600, height: 900 } });
  const page = await ctx.newPage();
  await page.goto(pathToFileURL(tmp).href, { waitUntil: 'load' });
  await page.screenshot({ path: join(salida, `tablero-${ancho}.png`), fullPage: true });
  rmSync(tmp);
  await ctx.close();
}
await navegador.close();

// tablero.md para el PR/MR: sin imágenes de terceros, sólo enlaces.
const md = [
  `### Tablero de comparación — ${fecha}`,
  '',
  `Nivel visual: **${nivel ?? 'sin definir'}** · escala 1 a 5 · ⚠️ = las referencias promedian 2 puntos o más por encima`,
  '',
  `| Criterio | Nuestra | ${referencias.map((r) => `[${r.nombre.replace(/[|[\]]/g, ' ')}](${r.url})`).join(' | ')} | Promedio refs. | |`,
  `|---|---|${referencias.map(() => '---').join('|')}|---|---|`,
  ...CRITERIOS.map(
    ([c, t]) =>
      `| ${t} | ${nota(calif.nuestra?.[c])} | ${referencias.map((r) => nota(calif.referencias?.[r.url]?.[c])).join(' | ')} | ${fmt(promedio(c))} | ${brecha(c) ? '⚠️' : ''} |`,
  ),
  '',
  ...(calif.notas?.length ? [...calif.notas.map((n) => `- ${n}`), ''] : []),
  '_Las capturas de las referencias son internas (sitios de terceros) y no se adjuntan._',
  '',
];
writeFileSync(join(salida, 'tablero.md'), md.join('\n'));

const cargadas = referencias.filter((r) => !r.error).length;
const sinNuestras = [...paginas.values()].filter((a) => !a['375'] || !a['1440']).length + (paginas.size ? 0 : 1);
const sinCalificar = CRITERIOS.some(([c]) => !Number.isInteger(calif.nuestra?.[c]));
const ok = cargadas === referencias.length && sinNuestras === 0;
console.log(
  `RESULT ${ok ? 'OK' : 'INCOMPLETO'} ${paginas.size} páginas nuestras · ${cargadas} de ${referencias.length} referencias` +
    (referencias.length < 3 ? ' · ⚠️ menos de 3 referencias (docs/18)' : '') +
    (sinNuestras ? ` · faltan capturas nuestras de 375 o 1440 (corre capturas.sh)` : '') +
    (sinCalificar ? ' · sin calificar: mira tablero-375.png y tablero-1440.png y vuelve con --calificaciones' : '') +
    ` · ${basename(salida)}/tablero.html`,
);
for (const r of referencias.filter((r) => r.error)) console.log(`  no cargó ${r.nombre} (${r.url}): ${r.error}`);
process.exit(ok ? 0 : 1);
