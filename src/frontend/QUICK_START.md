# Quick Start Guide

## Development

```bash
# Install dependencies
npm install

# Start development server
npm run dev
```

Visit `http://localhost:5173`

## Production Build

```bash
# Build for production
npm run build

# Preview the build
npm run preview
```

## Testing

```bash
# Run all tests
npm run test

# Run tests in watch mode
npm run test:watch

# Run tests with UI
npm run test:ui
```

## Type Checking

```bash
# Check TypeScript types
npm run type-check
```

## Environment Configuration

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Update the values in `.env` for your local setup

3. For production, update `.env.production`

## Common Commands

| Command | Description |
|---------|-------------|
| `npm run dev` | Start development server |
| `npm run build` | Build for production |
| `npm run build:prod` | Build with production mode |
| `npm run preview` | Preview production build |
| `npm run test` | Run tests once |
| `npm run test:watch` | Run tests in watch mode |
| `npm run type-check` | Check TypeScript types |
| `npm run lint` | Lint code |

## Project Structure

```
src/frontend/
├── src/
│   ├── components/     # React components
│   ├── hooks/          # Custom React hooks
│   ├── types/          # TypeScript type definitions
│   ├── utils/          # Utility functions
│   ├── config/         # Environment configuration
│   ├── styles/         # Global styles
│   ├── App.tsx         # Main app component
│   └── main.tsx        # Entry point
├── public/             # Static assets
├── dist/               # Build output (generated)
├── .env                # Local environment (not committed)
├── .env.example        # Example environment (committed)
├── .env.production     # Production environment (committed)
├── vite.config.ts      # Vite configuration
├── package.json        # Dependencies and scripts
└── tsconfig.json       # TypeScript configuration
```

## Troubleshooting

### Port Already in Use

If port 5173 is already in use, Vite will automatically try the next available port.

### Build Fails

1. Check TypeScript errors: `npm run type-check`
2. Clear node_modules and reinstall: `rm -rf node_modules && npm install`
3. Clear Vite cache: `rm -rf node_modules/.vite`

### Tests Fail

1. Make sure all dependencies are installed: `npm install`
2. Check for TypeScript errors: `npm run type-check`
3. Run tests with verbose output: `npm run test -- --reporter=verbose`

## Documentation

- **BUILD.md** - Detailed build configuration
- **DEPLOYMENT.md** - Deployment guide
- **BUILD_SUMMARY.md** - Configuration summary
- **README.md** - Project overview

## Support

For more help, see the main project README or check the documentation files listed above.
