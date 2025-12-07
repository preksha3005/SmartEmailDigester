/**
 * Copy digest files to public directory for Vite to serve
 * Run this script before starting the dev server
 */

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const sourceDir = path.resolve(__dirname, '../../digest');
const targetDir = path.resolve(__dirname, 'public/digest');

// Create target directory if it doesn't exist
if (!fs.existsSync(targetDir)) {
  fs.mkdirSync(targetDir, { recursive: true });
}

// Copy all JSON files
const files = fs.readdirSync(sourceDir);
const jsonFiles = files.filter(f => f.endsWith('.json'));

console.log(`Copying ${jsonFiles.length} digest files...`);

jsonFiles.forEach(file => {
  const source = path.join(sourceDir, file);
  const target = path.join(targetDir, file);
  fs.copyFileSync(source, target);
  console.log(`  ✓ ${file}`);
});

console.log('Done! Digest files copied to public/digest/');
