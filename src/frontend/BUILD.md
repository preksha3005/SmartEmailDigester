# Frontend Build Configuration

This document describes the build configuration for the Inbox Whisperer frontend.

## Environment Variables

The frontend uses environment variables to configure paths and settings. These are defined in `.env` files and prefixed with `VITE_` to be exposed to the client.

### Available Environment Variables

- `VITE_BACKEND_SCRIPT_PATH`: Path to the Python backend script (relative to project root)
- `VITE_PYTHON_EXECUTABLE`: Python executable path (default: `python`)
- `VITE_CONFIG_PATH`: Config file path (relative to project root)
- `VITE_API_ENDPOINT`: API endpoint for backend execution
- `VITE_DIGEST_DIR`: Digest directory path (relative to project root)

### Environment Files

- `.env`: Local development environment (not committed to git)
- `.env.example`: Example environment file (committed to git)
- `.env.production`: Production environment configuration (committed to git)

## Build Scripts

### Development

```bash
npm run dev
```

Starts the Vite development server with hot module replacement.

### Production Build

```bash
npm run build
```

Builds the application for production with TypeScript compilation and Vite bundling.

```bash
npm run build:prod
```

Explicitly builds in production mode.

```bash
npm run build:clean
```

Removes the `dist` directory and performs a fresh build.

### Preview

```bash
npm run preview
```

Previews the production build locally.

```bash
npm run preview:prod
```

Previews the production build in production mode.

### Type Checking

```bash
npm run type-check
```

Runs TypeScript type checking without emitting files.

## Build Configuration

The build is configured in `vite.config.ts` with the following optimizations:

### Code Splitting

The build automatically splits code into chunks for better caching:

- `react-vendor`: React and React DOM
- `icons`: React Icons library
- `utils`: Date-fns utility library

### Output

- **Directory**: `dist/`
- **Sourcemaps**: Enabled for debugging
- **Minification**: ESBuild (fast and efficient)
- **Target**: ESNext (modern browsers)

### Asset Handling

- Files smaller than 4KB are inlined as base64
- Larger assets are copied to the output directory with hashed filenames

## Production Deployment

1. **Set up environment variables**:
   - Copy `.env.example` to `.env.production`
   - Update paths and settings for your production environment

2. **Build the application**:
   ```bash
   npm run build:prod
   ```

3. **Test the build locally**:
   ```bash
   npm run preview:prod
   ```

4. **Deploy the `dist/` directory** to your web server or hosting platform.

## Configuration Access

Environment variables are accessed through the `src/config/env.ts` module:

```typescript
import { env } from '@/config';

console.log(env.backendScriptPath);
console.log(env.digestDir);
```

## Troubleshooting

### Build Fails with TypeScript Errors

Run type checking to see detailed errors:
```bash
npm run type-check
```

### Environment Variables Not Working

1. Ensure variables are prefixed with `VITE_`
2. Restart the dev server after changing `.env` files
3. Check that `.env` files are in the `src/frontend/` directory

### Large Bundle Size

Check the bundle analysis by building with:
```bash
npm run build -- --mode production
```

Review the chunk sizes in the build output and adjust `manualChunks` in `vite.config.ts` if needed.
