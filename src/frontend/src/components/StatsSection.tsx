import { MdEmail, MdWarning, MdPieChart } from 'react-icons/md';
import type { Digest } from '../types';
import { getCategoryIcon, getCategoryColor } from '../utils/categoryIcons';
import { sanitizeText } from '../utils/sanitize';

interface StatsSectionProps {
  digest: Digest;
}

/**
 * StatsSection component displays email statistics and distribution
 * 
 * Security: Category names are sanitized before rendering to prevent XSS attacks.
 * 
 * Requirements: 11.1, 11.2, 11.3, 11.4, 16.4
 * - 11.1: Display total number of emails processed
 * - 11.2: Highlight the count of urgent emails
 * - 11.3: Show the percentage distribution across categories
 * - 11.4: Use visual indicators (icons, colors)
 * - 16.4: Sanitize content before rendering
 */
export function StatsSection({ digest }: StatsSectionProps) {
  const { total_emails, urgent_count, stats } = digest;

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm hover:shadow-card-hover border border-gray-200 dark:border-gray-700 p-4 sm:p-6 transition-all duration-300 animate-fadeIn">
      {/* Header */}
      <div className="flex items-center gap-2 mb-3 sm:mb-4">
        <MdPieChart className="text-xl sm:text-2xl text-blue-600 dark:text-blue-400 transition-transform duration-200 hover:scale-110" aria-hidden="true" />
        <h2 className="text-lg sm:text-xl font-semibold text-gray-900 dark:text-gray-100">
          Email Statistics
        </h2>
      </div>

      {/* Main stats row - responsive grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 sm:gap-4 mb-4 sm:mb-6">
        {/* Total emails */}
        <div className="flex items-center gap-2 sm:gap-3 p-3 sm:p-4 bg-gray-50 dark:bg-gray-750 rounded-lg transition-all duration-200 hover:bg-gray-100 dark:hover:bg-gray-700 hover:scale-105 cursor-default group">
          <div className="flex-shrink-0">
            <MdEmail className="text-2xl sm:text-3xl text-blue-600 dark:text-blue-400 transition-transform duration-200 group-hover:scale-110" aria-hidden="true" />
          </div>
          <div>
            <p className="text-xs sm:text-sm text-gray-600 dark:text-gray-400 transition-colors duration-200">Total Emails</p>
            <p className="text-xl sm:text-2xl font-bold text-gray-900 dark:text-gray-100 transition-colors duration-200">
              {total_emails}
            </p>
          </div>
        </div>

        {/* Urgent emails */}
        <div className="flex items-center gap-2 sm:gap-3 p-3 sm:p-4 bg-red-50 dark:bg-red-900/20 rounded-lg border-2 border-red-200 dark:border-red-800 transition-all duration-200 hover:bg-red-100 dark:hover:bg-red-900/30 hover:scale-105 hover:border-red-300 dark:hover:border-red-700 cursor-default group">
          <div className="flex-shrink-0">
            <MdWarning className="text-2xl sm:text-3xl text-red-600 dark:text-red-400 transition-transform duration-200 group-hover:scale-110 group-hover:animate-pulse" aria-hidden="true" />
          </div>
          <div>
            <p className="text-xs sm:text-sm text-red-700 dark:text-red-300 font-medium transition-colors duration-200">Urgent Emails</p>
            <p className="text-xl sm:text-2xl font-bold text-red-700 dark:text-red-300 transition-colors duration-200">
              {urgent_count}
            </p>
          </div>
        </div>
      </div>

      {/* Category distribution */}
      <div>
        <h3 className="text-xs sm:text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2 sm:mb-3">
          Distribution by Category
        </h3>
        <div className="space-y-2">
          {stats.map((stat) => {
            const Icon = getCategoryIcon(stat.category);
            const iconColor = getCategoryColor(stat.category);
            
            // Sanitize category name for XSS protection (Requirement 16.4)
            const safeCategory = sanitizeText(stat.category);
            
            return (
              <div key={stat.category} className="flex items-center gap-2 sm:gap-3">
                {/* Category icon and name */}
                <div className="flex items-center gap-1.5 sm:gap-2 min-w-[100px] sm:min-w-[140px]">
                  <Icon className={`text-base sm:text-lg ${iconColor} flex-shrink-0`} aria-hidden="true" />
                  <span className="text-xs sm:text-sm font-medium text-gray-700 dark:text-gray-300 truncate">
                    {safeCategory}
                  </span>
                </div>

                {/* Progress bar */}
                <div className="flex-1 flex items-center gap-1.5 sm:gap-2">
                  <div className="flex-1 bg-gray-200 dark:bg-gray-700 rounded-full h-2 overflow-hidden hover:h-2.5 transition-all duration-200">
                    <div
                      className="h-full bg-blue-600 dark:bg-blue-400 rounded-full transition-all duration-500 hover:bg-blue-700 dark:hover:bg-blue-300"
                      style={{ width: `${stat.percentage}%` }}
                      role="progressbar"
                      aria-valuenow={stat.percentage}
                      aria-valuemin={0}
                      aria-valuemax={100}
                      aria-label={`${safeCategory} percentage`}
                    />
                  </div>
                  
                  {/* Count and percentage */}
                  <div className="flex items-center gap-1 sm:gap-2 min-w-[60px] sm:min-w-[80px] justify-end">
                    <span className="text-xs sm:text-sm font-semibold text-gray-900 dark:text-gray-100">
                      {stat.count}
                    </span>
                    <span className="text-xs text-gray-500 dark:text-gray-400">
                      ({stat.percentage.toFixed(1)}%)
                    </span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Empty state */}
      {stats.length === 0 && (
        <div className="text-center py-8 text-gray-500 dark:text-gray-400">
          <p>No email statistics available</p>
        </div>
      )}
    </div>
  );
}
