/**
 * useBackendExecution Hook
 * 
 * Custom hook to trigger backend script execution and track its status.
 * Provides functionality to execute the Python backend script, monitor execution status,
 * and capture output/errors.
 * 
 * Requirements: 10.2, 10.3
 * - 10.2: Generate button triggers backend execution
 * - 10.3: Display loading state during backend execution
 */

import { useState, useCallback } from 'react';

/**
 * Execution status states
 */
export type ExecutionStatus = 'idle' | 'running' | 'success' | 'error';

/**
 * Result of a backend execution
 */
export interface ExecutionResult {
  /** Whether the execution was successful */
  success: boolean;
  /** Standard output from the backend process */
  stdout?: string;
  /** Standard error from the backend process */
  stderr?: string;
  /** Error message if execution failed */
  error?: string;
  /** Exit code from the process */
  exitCode?: number;
}

/**
 * Return type for the useBackendExecution hook
 */
export interface UseBackendExecutionReturn {
  /** Current execution status */
  status: ExecutionStatus;
  /** Whether backend is currently executing */
  isRunning: boolean;
  /** Result of the last execution */
  result: ExecutionResult | null;
  /** Function to trigger backend execution */
  execute: () => Promise<void>;
  /** Function to reset the execution state */
  reset: () => void;
}

/**
 * Custom hook to manage backend script execution
 * 
 * This hook provides a way to trigger the Python backend script from the frontend,
 * track its execution status, and capture output. It uses a backend API endpoint
 * to execute the script.
 * 
 * @param apiEndpoint - The API endpoint to trigger backend execution (default: '/api/generate-digest')
 * @returns Object containing execution state and control functions
 * 
 * @example
 * ```tsx
 * function MyComponent() {
 *   const { status, isRunning, execute, result } = useBackendExecution();
 *   
 *   return (
 *     <button onClick={execute} disabled={isRunning}>
 *       {isRunning ? 'Generating...' : 'Generate Digest'}
 *     </button>
 *   );
 * }
 * ```
 */
export function useBackendExecution(
  apiEndpoint: string = '/api/generate-digest'
): UseBackendExecutionReturn {
  const [status, setStatus] = useState<ExecutionStatus>('idle');
  const [result, setResult] = useState<ExecutionResult | null>(null);

  /**
   * Execute the backend script
   */
  const execute = useCallback(async () => {
    // Prevent concurrent executions
    if (status === 'running') {
      return;
    }

    setStatus('running');
    setResult(null);

    try {
      // Call the backend API endpoint to trigger script execution
      const response = await fetch(apiEndpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        // Optional: send configuration or parameters
        body: JSON.stringify({
          config: 'config/config.yaml',
        }),
      });

      // Parse the response
      const data = await response.json();

      if (response.ok && data.success) {
        // Execution succeeded
        setResult({
          success: true,
          stdout: data.stdout || '',
          stderr: data.stderr || '',
          exitCode: data.exitCode || 0,
        });
        setStatus('success');
      } else {
        // Execution failed
        setResult({
          success: false,
          stdout: data.stdout || '',
          stderr: data.stderr || '',
          error: data.error || 'Backend execution failed',
          exitCode: data.exitCode || 1,
        });
        setStatus('error');
      }
    } catch (error) {
      // Network or other error
      const errorMessage = error instanceof Error ? error.message : 'Unknown error occurred';
      
      setResult({
        success: false,
        error: `Failed to execute backend: ${errorMessage}`,
      });
      setStatus('error');
    }
  }, [apiEndpoint, status]);

  /**
   * Reset the execution state
   */
  const reset = useCallback(() => {
    setStatus('idle');
    setResult(null);
  }, []);

  return {
    status,
    isRunning: status === 'running',
    result,
    execute,
    reset,
  };
}
