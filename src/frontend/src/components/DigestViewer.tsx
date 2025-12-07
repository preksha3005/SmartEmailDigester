/**
 * DigestViewer Component
 * 
 * Main view component that displays the email digest with all its sections.
 * 
 * Requirements: 9.1, 9.2, 9.5
 * - 9.1: Display the most recent email digest
 * - 9.2: Render category cards for each email category
 * - 9.5: Display message when digest contains no emails
 */

import { format } from 'date-fns';
import { MdRefresh } from 'react-icons/md';
import type { Digest } from '../types';
import { StatsSection } from './StatsSection';
import { CategoryCard } from './CategoryCard';

export interface DigestViewerProps {
  /** The digest to display */
  digest: Digest | null;
  /** Callback to trigger new digest generation */
  onGenerateNew: () => void;
  /** Whether backend is currently generating a digest */
  isGenerating: boolean;
}

/**
 * Format a timestamp for display in the header
 */
function formatDigestTimestamp(timestamp: string): string {
  try {
    const date = new Date(timestamp);
    return format(date, 'EEEE, MMMM d, yyyy \'at\' h:mm a');
  } catch {
    return timestamp;
  }
}

/**
 * DigestViewer component displays the complete email digest
 */
export function DigestViewer({
  digest,
  onGenerateNew,
  isGenerating,
}: DigestViewerProps) {
  // Handle empty digest state
  if (!digest) {
    return (
      <div className="text-center py-16 animate-fadeIn">
        <div className="max-w-md mx-auto">
          <div className="text-6xl mb-4 animate-pulse">📭</div>
          <h2 className="text-2xl font-semibold text-gray-900 dark:text-gray-100 mb-2">
            No Digest Available
          </h2>
          <p className="text-gray-600 dark:text-gray-400 mb-6">
            Generate your first digest to see your email summary here.
          </p>
          <button
            onClick={onGenerateNew}
            disabled={isGenerating}
            className={`
              inline-flex items-center gap-2 px-4 sm:px-6 py-2.5 sm:py-3
              bg-blue-600 hover:bg-blue-700 dark:bg-blue-500 dark:hover:bg-blue-600
              text-white text-sm sm:text-base font-medium rounded-lg
              shadow-button hover:shadow-button-hover
              transition-all duration-200
              focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2
              dark:focus:ring-offset-gray-900
              min-h-[44px] touch-manipulation group
              ${isGenerating ? 'opacity-50 cursor-not-allowed' : 'hover:scale-105 active:scale-95'}
            `}
            aria-label="Generate new digest"
          >
            {isGenerating ? (
              <>
                <MdRefresh className="text-lg sm:text-xl animate-spin" aria-hidden="true" />
                <span className="hidden sm:inline">Generating...</span>
                <span className="sm:hidden">Generating</span>
              </>
            ) : (
              <>
                <MdRefresh className="text-lg sm:text-xl transition-transform duration-200 group-hover:rotate-180" aria-hidden="true" />
                <span className="hidden sm:inline">Generate Digest</span>
                <span className="sm:hidden">Generate</span>
              </>
            )}
          </button>
        </div>
      </div>
    );
  }

  // Handle empty inbox state (digest exists but has no emails)
  if (digest.total_emails === 0) {
    return (
      <div className="space-y-6 animate-fadeIn">
        {/* Header with timestamp and generate button */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h2 className="text-2xl font-bold text-gray-900 dark:text-gray-100">
              Email Digest
            </h2>
            <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
              {formatDigestTimestamp(digest.timestamp)}
            </p>
          </div>
          <button
            onClick={onGenerateNew}
            disabled={isGenerating}
            className={`
              inline-flex items-center gap-2 px-4 sm:px-6 py-2.5 sm:py-3
              bg-blue-600 hover:bg-blue-700 dark:bg-blue-500 dark:hover:bg-blue-600
              text-white text-sm sm:text-base font-medium rounded-lg
              shadow-button hover:shadow-button-hover
              transition-all duration-200
              focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2
              dark:focus:ring-offset-gray-900
              min-h-[44px] touch-manipulation group
              ${isGenerating ? 'opacity-50 cursor-not-allowed' : 'hover:scale-105 active:scale-95'}
            `}
            aria-label="Generate new digest"
          >
            {isGenerating ? (
              <>
                <MdRefresh className="text-lg sm:text-xl animate-spin" aria-hidden="true" />
                <span className="hidden sm:inline">Generating...</span>
                <span className="sm:hidden">Generating</span>
              </>
            ) : (
              <>
                <MdRefresh className="text-lg sm:text-xl transition-transform duration-200 group-hover:rotate-180" aria-hidden="true" />
                <span className="hidden sm:inline">Generate Digest</span>
                <span className="sm:hidden">Generate</span>
              </>
            )}
          </button>
        </div>

        {/* Empty inbox message */}
        <div className="text-center py-16 bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 transition-all duration-300 hover:shadow-card-hover">
          <div className="text-6xl mb-4 animate-pulse">🎉</div>
          <h3 className="text-2xl font-semibold text-gray-900 dark:text-gray-100 mb-2">
            Inbox Zero!
          </h3>
          <p className="text-gray-600 dark:text-gray-400">
            You have no unread emails. Enjoy your clean inbox!
          </p>
        </div>
      </div>
    );
  }

  // Main digest view with emails
  return (
    <div className="space-y-6 animate-fadeIn">
      {/* Header with timestamp and generate button */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-gray-900 dark:text-gray-100">
            Email Digest
          </h2>
          <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
            {formatDigestTimestamp(digest.timestamp)}
          </p>
        </div>
        <button
          onClick={onGenerateNew}
          disabled={isGenerating}
          className={`
            inline-flex items-center gap-2 px-4 py-2
            bg-blue-600 hover:bg-blue-700 dark:bg-blue-500 dark:hover:bg-blue-600
            text-white font-medium rounded-lg
            shadow-button hover:shadow-button-hover
            transition-all duration-200
            focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2
            dark:focus:ring-offset-gray-900 group
            ${isGenerating ? 'opacity-50 cursor-not-allowed' : 'hover:scale-105 active:scale-95'}
          `}
          aria-label="Generate new digest"
        >
          {isGenerating ? (
            <>
              <MdRefresh className="text-xl animate-spin" aria-hidden="true" />
              Generating...
            </>
          ) : (
            <>
              <MdRefresh className="text-xl transition-transform duration-200 group-hover:rotate-180" aria-hidden="true" />
              Generate Digest
            </>
          )}
        </button>
      </div>

      {/* Stats Section */}
      <StatsSection digest={digest} />

      {/* Category Cards Grid - Responsive: single column on mobile, 2 columns on tablet, 3 columns on desktop */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3 sm:gap-4">
        {digest.categories.map((category) => {
          const emails = digest.emails_by_category[category] || [];
          // Only render categories that have emails
          if (emails.length === 0) {
            return null;
          }
          return (
            <CategoryCard
              key={category}
              category={category}
              emails={emails}
            />
          );
        })}
      </div>
    </div>
  );
}
