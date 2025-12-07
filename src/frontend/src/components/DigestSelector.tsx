/**
 * DigestSelector Component
 * 
 * Displays a dropdown of available digests with timestamps.
 * Allows users to select and view past digests.
 * 
 * Requirements: 13.1, 13.2, 13.3
 */

import { format } from 'date-fns';
import type { DigestMetadata } from '../types';

export interface DigestSelectorProps {
  /** List of available digests */
  digests: DigestMetadata[];
  /** Currently selected digest ID */
  currentDigestId: string | null;
  /** Callback when a digest is selected */
  onSelect: (digestId: string) => void;
  /** Optional loading state */
  isLoading?: boolean;
}

/**
 * Format a timestamp for display in the selector
 */
function formatDigestTimestamp(timestamp: string): string {
  try {
    const date = new Date(timestamp);
    return format(date, 'MMM d, yyyy h:mm a');
  } catch {
    return timestamp;
  }
}

/**
 * DigestSelector component for selecting past digests
 */
export function DigestSelector({
  digests,
  currentDigestId,
  onSelect,
  isLoading = false,
}: DigestSelectorProps) {
  // Handle selection change
  const handleChange = (event: React.ChangeEvent<HTMLSelectElement>) => {
    const selectedId = event.target.value;
    if (selectedId && selectedId !== currentDigestId) {
      onSelect(selectedId);
    }
  };

  // If no digests available, show a message
  if (digests.length === 0 && !isLoading) {
    return (
      <div className="text-sm text-gray-500 dark:text-gray-400">
        No digests available. Generate your first digest to get started.
      </div>
    );
  }

  return (
    <div className="relative inline-block w-full sm:w-auto">
      <label htmlFor="digest-selector" className="sr-only">
        Select a digest
      </label>
      <select
        id="digest-selector"
        value={currentDigestId || ''}
        onChange={handleChange}
        disabled={isLoading || digests.length === 0}
        className={`
          appearance-none
          w-full sm:w-auto
          px-3 sm:px-4 py-2 pr-10
          bg-white dark:bg-gray-800
          border border-gray-300 dark:border-gray-600
          rounded-lg
          text-xs sm:text-sm text-gray-900 dark:text-gray-100
          focus:outline-none focus:ring-2 focus:ring-blue-500 dark:focus:ring-blue-400
          transition-all duration-200
          min-h-[44px] touch-manipulation
          ${isLoading || digests.length === 0 ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer hover:border-gray-400 dark:hover:border-gray-500 hover:shadow-button'}
        `}
        aria-label="Select digest"
      >
        {isLoading ? (
          <option value="">Loading digests...</option>
        ) : (
          <>
            {digests.length === 0 && (
              <option value="">No digests available</option>
            )}
            {digests.map((digest) => (
              <option
                key={digest.id}
                value={digest.id}
                className="bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100"
              >
                {formatDigestTimestamp(digest.timestamp)} ({digest.email_count} emails)
              </option>
            ))}
          </>
        )}
      </select>
      
      {/* Custom dropdown arrow */}
      <div className="absolute inset-y-0 right-0 flex items-center pr-3 pointer-events-none">
        <svg
          className="w-4 h-4 text-gray-500 dark:text-gray-400"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
          xmlns="http://www.w3.org/2000/svg"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M19 9l-7 7-7-7"
          />
        </svg>
      </div>
    </div>
  );
}
