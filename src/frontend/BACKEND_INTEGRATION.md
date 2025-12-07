# Backend Execution Integration

## Overview

The frontend integrates with the Python backend script through the `useBackendExecution` hook. This hook provides a clean interface for triggering digest generation from the UI.

## Implementation Details

### Hook: `useBackendExecution`

Located in `src/hooks/useBackendExecution.ts`, this custom React hook manages:

- **Execution Status**: Tracks whether the backend is idle, running, succeeded, or failed
- **Result Capture**: Captures stdout, stderr, and exit codes from backend execution
- **Error Handling**: Gracefully handles network errors and backend failures

### Integration in App Component

The `App.tsx` component uses the hook to:

1. **Trigger Execution**: When the "Generate Digest" button is clicked
2. **Show Loading State**: Display a loading indicator while the backend runs (Requirement 10.3)
3. **Handle Errors**: Display error messages if execution fails (Requirement 10.5)
4. **Auto-Refresh**: Automatically reload the digest after successful execution (Requirement 10.4)

## Backend API Endpoint Required

The frontend expects a backend API endpoint at `/api/generate-digest` (configurable) that:

### Request

- **Method**: POST
- **Content-Type**: application/json
- **Body**:
  ```json
  {
    "config": "config/config.yaml"
  }
  ```

### Response (Success)

```json
{
  "success": true,
  "stdout": "Done! Processed 42 emails in 45.2 seconds",
  "stderr": "",
  "exitCode": 0
}
```

### Response (Failure)

```json
{
  "success": false,
  "stdout": "[INFO] Loading configuration...",
  "stderr": "Error: Failed to connect to IMAP server",
  "error": "Backend execution failed",
  "exitCode": 1
}
```

## Setting Up the Backend API

To enable the "Generate Digest" button functionality, you need to create a simple API server that:

1. Receives POST requests at `/api/generate-digest`
2. Executes the Python backend script: `python -m src.backend.main`
3. Captures stdout and stderr
4. Returns the execution result as JSON

### Example Implementation (Node.js/Express)

```javascript
const express = require('express');
const { spawn } = require('child_process');
const app = express();

app.use(express.json());

app.post('/api/generate-digest', (req, res) => {
  const configPath = req.body.config || 'config/config.yaml';
  
  const process = spawn('python', ['-m', 'src.backend.main', '--config', configPath]);
  
  let stdout = '';
  let stderr = '';
  
  process.stdout.on('data', (data) => {
    stdout += data.toString();
  });
  
  process.stderr.on('data', (data) => {
    stderr += data.toString();
  });
  
  process.on('close', (exitCode) => {
    res.json({
      success: exitCode === 0,
      stdout,
      stderr,
      exitCode,
      error: exitCode !== 0 ? 'Backend execution failed' : undefined
    });
  });
});

app.listen(3001, () => {
  console.log('Backend API server running on port 3001');
});
```

### Alternative: Vite Proxy Configuration

For development, you can configure Vite to proxy API requests to a separate backend server:

```javascript
// vite.config.ts
export default {
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:3001',
        changeOrigin: true
      }
    }
  }
}
```

## Testing Without Backend API

During development, if the backend API is not yet set up:

1. The "Generate Digest" button will show an error message
2. You can still view existing digest files by placing them in the `public/digest/` directory
3. The error handling will display the network error gracefully

## Requirements Satisfied

- ✅ **10.2**: Generate button triggers backend execution
- ✅ **10.3**: Loading state displayed during backend execution
- ✅ **10.4**: Auto-refresh after successful completion
- ✅ **10.5**: Error messages displayed on failure
