import { useState, useEffect } from 'react';
import { useTheme, useBackendExecution } from './hooks';
import { ThemeToggle, DigestViewer, DigestSelector } from './components';
import { getMostRecentDigest, getAllDigests, loadDigestFile } from './utils';
import type { Digest, DigestMetadata } from './types';
import './App.css';

/**
 * Main App Component
 * 
 * Security Features:
 * - All data loading is restricted to local digest files (Requirement 16.4)
 * - Email content is sanitized before rendering to prevent XSS attacks (Requirement 16.4)
 * - React's JSX provides automatic escaping of content
 * - No use of dangerouslySetInnerHTML anywhere in the application
 */
function App() {
  const { theme, toggleTheme } = useTheme();
  const { isRunning, execute, status, result } = useBackendExecution();
  const [digest, setDigest] = useState<Digest | null>(null);
  const [availableDigests, setAvailableDigests] = useState<DigestMetadata[]>([]);
  const [currentDigestId, setCurrentDigestId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isLoadingDigests, setIsLoadingDigests] = useState(true);

  /**
   * Load available digests on mount
   * Requirement 13.1: List all available digest files
   */
  useEffect(() => {
    loadAvailableDigests();
  }, []);

  /**
   * Load the most recent digest on mount
   * Requirement 9.1: Display the most recent email digest
   */
  useEffect(() => {
    loadDigest();
  }, []);

  /**
   * Auto-refresh digest after successful backend execution
   * Requirement 10.4: Automatically refresh digest after successful execution
   */
  useEffect(() => {
    if (status === 'success') {
      // Wait a brief moment for file system to settle, then reload
      const timer = setTimeout(() => {
        loadDigest();
        loadAvailableDigests();
      }, 1000);
      
      return () => clearTimeout(timer);
    }
  }, [status]);

  /**
   * Load all available digests from the digest directory
   */
  const loadAvailableDigests = async () => {
    setIsLoadingDigests(true);
    
    try {
      const digests = await getAllDigests();
      setAvailableDigests(digests);
    } catch (err) {
      console.error('Failed to load available digests:', err);
      // Don't set error state here, as this is not critical
      setAvailableDigests([]);
    } finally {
      setIsLoadingDigests(false);
    }
  };

  /**
   * Load the most recent digest from the digest directory
   */
  const loadDigest = async () => {
    setIsLoading(true);
    setError(null);
    
    try {
      const latestDigest = await getMostRecentDigest();
      setDigest(latestDigest);
      
      // Set current digest ID based on timestamp
      if (latestDigest) {
        const digestId = `digest_${latestDigest.timestamp.replace(/[-:T]/g, '').substring(0, 15)}`;
        setCurrentDigestId(digestId);
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to load digest';
      setError(errorMessage);
      console.error('Failed to load digest:', err);
    } finally {
      setIsLoading(false);
    }
  };

  /**
   * Handle digest selection from DigestSelector
   * Requirement 13.2: Load and display selected past digest
   */
  const handleDigestSelect = async (digestId: string) => {
    setIsLoading(true);
    setError(null);
    
    try {
      // Find the selected digest metadata
      const selectedMetadata = availableDigests.find(d => d.id === digestId);
      if (!selectedMetadata) {
        throw new Error('Selected digest not found');
      }
      
      // Load the digest file
      const selectedDigest = await loadDigestFile(selectedMetadata.filename);
      setDigest(selectedDigest);
      setCurrentDigestId(digestId);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to load selected digest';
      setError(errorMessage);
      console.error('Failed to load selected digest:', err);
    } finally {
      setIsLoading(false);
    }
  };

  /**
   * Handle generate digest button click
   * Requirement 10.2: Generate button triggers backend execution
   */
  const handleGenerateDigest = async () => {
    setError(null);
    await execute();
  };

  return (
    <div className="min-h-screen bg-white dark:bg-gray-900 transition-colors duration-300">
      {/* Header with digest selector and theme toggle */}
      <header className="border-b border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 transition-colors duration-300">
        <div className="container mx-auto px-4 sm:px-6 py-3 sm:py-4">
          <div className="flex justify-between items-center mb-3 sm:mb-4">
            <h1 className="text-xl sm:text-2xl font-bold text-gray-900 dark:text-gray-100">
              Inbox Whisperer
            </h1>
            <ThemeToggle theme={theme} onToggle={toggleTheme} />
          </div>
          
          {/* Digest selector - Requirement 13.1, 13.2, 13.3 */}
          {availableDigests.length > 0 && (
            <div className="flex flex-col sm:flex-row sm:items-center gap-2 sm:gap-3">
              <label 
                htmlFor="digest-selector" 
                className="text-sm font-medium text-gray-700 dark:text-gray-300"
              >
                View Digest:
              </label>
              <DigestSelector
                digests={availableDigests}
                currentDigestId={currentDigestId}
                onSelect={handleDigestSelect}
                isLoading={isLoadingDigests}
              />
            </div>
          )}
        </div>
      </header>

      {/* Main content */}
      <main className="container mx-auto px-4 sm:px-6 py-6 sm:py-8">
        {/* Error message display - Requirement 10.5 */}
        {status === 'error' && result?.error && (
          <div className="mb-6 p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
            <div className="flex items-start gap-3">
              <span className="text-red-600 dark:text-red-400 text-xl">⚠️</span>
              <div className="flex-1">
                <h3 className="text-sm font-semibold text-red-800 dark:text-red-300 mb-1">
                  Failed to Generate Digest
                </h3>
                <p className="text-sm text-red-700 dark:text-red-400">
                  {result.error}
                </p>
                {result.stderr && (
                  <details className="mt-2">
                    <summary className="text-xs text-red-600 dark:text-red-400 cursor-pointer hover:underline">
                      Show error details
                    </summary>
                    <pre className="mt-2 text-xs text-red-700 dark:text-red-400 bg-red-100 dark:bg-red-900/30 p-2 rounded overflow-x-auto">
                      {result.stderr}
                    </pre>
                  </details>
                )}
              </div>
            </div>
          </div>
        )}

        {/* Loading state for initial digest load */}
        {isLoading && !digest ? (
          <div className="text-center py-16">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 dark:border-blue-400"></div>
            <p className="mt-4 text-gray-600 dark:text-gray-400">Loading digest...</p>
          </div>
        ) : error ? (
          <div className="text-center py-16">
            <div className="text-6xl mb-4">⚠️</div>
            <h2 className="text-2xl font-semibold text-gray-900 dark:text-gray-100 mb-2">
              Failed to Load Digest
            </h2>
            <p className="text-gray-600 dark:text-gray-400 mb-6">
              {error}
            </p>
            <button
              onClick={loadDigest}
              className="px-4 sm:px-6 py-2.5 sm:py-3 bg-blue-600 hover:bg-blue-700 dark:bg-blue-500 dark:hover:bg-blue-600 text-white text-sm sm:text-base font-medium rounded-lg shadow-button hover:shadow-button-hover transition-all duration-200 hover:scale-105 active:scale-95 min-h-[44px] touch-manipulation focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 dark:focus:ring-offset-gray-900"
            >
              Try Again
            </button>
          </div>
        ) : (
          <DigestViewer
            digest={digest}
            onGenerateNew={handleGenerateDigest}
            isGenerating={isRunning}
          />
        )}
      </main>
    </div>
  );
}

export default App;
