// Copie les fichiers du site (dossier parent) dans www/, embarqué dans l'application.
import { cpSync, rmSync, mkdirSync } from 'node:fs';
const files = ['index.html', 'cgv.html', 'mentions-legales.html', 'manifest.webmanifest',
  'favicon.png', 'apple-touch-icon.png', 'photo.jpg', 'partage.jpg', 'fonts', 'logo', 'icons'];
rmSync('www', { recursive: true, force: true });
mkdirSync('www');
for (const f of files) cpSync('../' + f, 'www/' + f, { recursive: true });
console.log('www/ prêt');
