/**
 * Environment Configuration
 * 
 * Centralized access to environment variables with type safety and defaults.
 * All environment variables are prefixed with VITE_ to be exposed to the client.
 */

/**
 * Environment configuration object
 */
export const env = {
  /**
   * Path to the Python backend script (relative to project root)
   */
  backendScriptPath: import.meta.env.VITE_BACKEND_SCRIPT_PATH || '../../src/backend/main.py',

  /**
   * Python executable path
   */
  pythonExecutable: import.meta.env.VITE_PYTHON_EXECUTABLE || 'python',

  /**
   * Config file path (relative to project root)
   */
  configPath: import.meta.env.VITE_CONFIG_PATH || '../../config/config.yaml',

  /**
   * API endpoint for backend execution
   */
  apiEndpoint: import.meta.env.VITE_API_ENDPOINT || '/api/generate-digest',

  /**
   * Digest directory path (relative to project root)
   */
  digestDir: import.meta.env.VITE_DIGEST_DIR || '../../digest',

  /**
   * Current mode (development or production)
   */
  mode: import.meta.env.MODE || 'development',

  /**
   * Whether running in production mode
   */
  isProduction: import.meta.env.PROD,

  /**
   * Whether running in development mode
   */
  isDevelopment: import.meta.env.DEV,
} as const;

/**
 * Validate that all required environment variables are set
 * @throws Error if required variables are missing
 */
export function validateEnv(): void {
  const required = [
    'backendScriptPath',
    'digestDir',
  ] as const;

  const missing = required.filter(key => !env[key]);

  if (missing.length > 0) {
    throw new Error(
      `Missing required environment variables: ${missing.join(', ')}\n` +
      'Please check your .env file and ensure all required variables are set.'
    );
  }
}

/**
 * Get environment info for debugging
 */
export function getEnvInfo(): Record<string, unknown> {
  return {
    mode: env.mode,
    isProduction: env.isProduction,
    isDevelopment: env.isDevelopment,
    backendScriptPath: env.backendScriptPath,
    digestDir: env.digestDir,
    apiEndpoint: env.apiEndpoint,
  };
}
