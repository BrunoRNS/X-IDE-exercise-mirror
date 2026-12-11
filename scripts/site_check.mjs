#!/usr/bin/env node
// Static checks for the public site: JS syntax, local asset references,
// root-absolute paths, duplicate IDs, and generated catalogue artifacts.
import { execFileSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const errors = [];
const jsFiles = [
  'assets/js/app.js',
  'assets/js/catalog.js',
  'assets/js/pdf-viewer.js',
  'assets/vendor/pdfjs/pdf.min.mjs',
  'assets/vendor/pdfjs/pdf.worker.min.mjs',
];

const temp = mkdtempSync(join(tmpdir(), 'site-check-'));
try {
  jsFiles.forEach((file, index) => {
    const target = join(temp, `${index}.mjs`);
    writeFileSync(target, readFileSync(join(root, file)));
    try {
      execFileSync(process.execPath, ['--check', target], { stdio: 'pipe' });
    } catch (error) {
      errors.push(`${file}: JavaScript syntax error\n${error.stderr || error.message}`);
    }
  });
} finally {
  rmSync(temp, { recursive: true, force: true });
}

const htmlFiles = ['index.html', 'assets/pdfjs/viewer.html'];
['assets/pdfjs/viewer.html', 'assets/vendor/pdfjs/pdf.min.mjs', 'assets/vendor/pdfjs/pdf.worker.min.mjs'].forEach(file => {
  if (!existsSync(join(root, file))) errors.push(`missing viewer dependency ${file}`);
});
htmlFiles.forEach(file => {
  const path = join(root, file);
  const html = readFileSync(path, 'utf8');
  for (const match of html.matchAll(/\b(?:href|src)="([^"]+)"/g)) {
    const value = match[1];
    if (!value || /^(?:https?:|mailto:|#|about:|data:)/.test(value)) continue;
    const target = resolve(dirname(path), value.split(/[?#]/)[0]);
    if (!existsSync(target)) errors.push(`${file}: missing local reference ${value}`);
  }
  if (/\b(?:href|src)="\/[^/]/.test(html)) {
    errors.push(`${file}: root-absolute reference breaks GitHub Pages subpaths`);
  }
  const ids = [...html.matchAll(/\bid="([^"]+)"/g)].map(match => match[1]);
  const duplicates = [...new Set(ids.filter((id, index) => ids.indexOf(id) !== index))];
  if (duplicates.length) errors.push(`${file}: duplicate IDs ${duplicates.join(', ')}`);
  const references = [
    ...[...html.matchAll(/\bfor="([^"]+)"/g)].map(match => match[1]),
    ...[...html.matchAll(/\baria-labelledby="([^"]+)"/g)].flatMap(match => match[1].split(/\s+/)),
  ];
  references.filter(Boolean).forEach(id => {
    if (!ids.includes(id)) errors.push(`${file}: reference to missing ID ${id}`);
  });
});

['assets/css/site.css', 'assets/css/pdf-viewer.css'].forEach(file => {
  const css = readFileSync(join(root, file), 'utf8');
  if (/url\(\s*['"]?\/[^/]/.test(css)) errors.push(`${file}: root-absolute url() breaks GitHub Pages subpaths`);
});

const catalogPath = join(root, 'data/catalog.json');
if (existsSync(catalogPath)) {
  const catalog = JSON.parse(readFileSync(catalogPath, 'utf8'));
  if (!Array.isArray(catalog)) errors.push('data/catalog.json: expected a JSON array');
  else catalog.forEach(item => {
    ['pdf', 'package', 'sha256'].forEach(key => {
      if (!item[key]) return;
      const target = join(root, 'public', item[key]);
      if (!existsSync(target)) errors.push(`data/catalog.json: ${item.id || '?'} ${key} missing at public/${item[key]}`);
    });
  });
}

if (errors.length) {
  console.error(`site_check: ${errors.length} problem(s)`);
  errors.forEach(error => console.error(`- ${error}`));
  process.exit(1);
}
console.log('site_check: OK');
