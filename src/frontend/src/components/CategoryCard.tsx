import { useState } from 'react';
import { MdExpandMore, MdExpandLess } from 'react-icons/md';
import type { ProcessedEmail } from '../types';
import { EmailItem } from './EmailItem';
import { getCategoryIcon, getCategoryColor } from '../utils/categoryIcons';
import { sanitizeText } from '../utils/sanitize';

interface CategoryCardProps {
  category: string;
  emails: ProcessedEmail[];
}

/**
 * CategoryCard component displays emails grouped by category
 * 
 * Security: Category names are sanitized before rendering to prevent XSS attacks.
 * 
 * Requirements: 9.2, 9.3, 10.1, 16.4
 * - 9.2: Render category cards for each email category
 * - 9.3: Display icon, category name, and email count
 * - 10.1: Toggle visibility of emails within category
 * - 16.4: Sanitize content before rendering
 */
export function CategoryCard({ category, emails }: CategoryCardProps) {
  const [isExpanded, setIsExpanded] = useState(false);
  
  const Icon = getCategoryIcon(category);
  const iconColor = getCategoryColor(category);
  const emailCount = emails.length;

  // Sanitize category name for XSS protection (Requirement 16.4)
  const safeCategory = sanitizeText(category);

  const handleToggle = () => {
    setIsExpanded(!isExpanded);
  };

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm hover:shadow-card-hover border border-gray-200 dark:border-gray-700 overflow-hidden transition-all duration-300 hover:scale-[1.02] animate-fadeIn">
      {/* Header - clickable to toggle with touch-friendly tap target */}
      <button
        onClick={handleToggle}
        className="w-full px-3 sm:px-4 py-3 sm:py-3.5 flex items-center justify-between hover:bg-gray-50 dark:hover:bg-gray-750 active:bg-gray-100 dark:active:bg-gray-700 transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-inset min-h-[48px] touch-manipulation group"
        aria-expanded={isExpanded}
        aria-label={`${isExpanded ? 'Collapse' : 'Expand'} ${safeCategory} category`}
      >
        <div className="flex items-center gap-2 sm:gap-3">
          {/* Category icon */}
          <Icon className={`text-xl sm:text-2xl ${iconColor} transition-transform duration-200 group-hover:scale-110`} aria-hidden="true" />
          
          {/* Category name */}
          <h3 className="text-base sm:text-lg font-semibold text-gray-900 dark:text-gray-100 transition-colors duration-200">
            {safeCategory}
          </h3>
          
          {/* Email count badge */}
          <span className="inline-flex items-center justify-center px-2 sm:px-2.5 py-0.5 rounded-full text-xs font-medium bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200 transition-all duration-200 group-hover:bg-blue-100 dark:group-hover:bg-blue-900/30 group-hover:text-blue-700 dark:group-hover:text-blue-300">
            {emailCount}
          </span>
        </div>

        {/* Expand/collapse icon */}
        <div className="text-gray-500 dark:text-gray-400 transition-all duration-200 group-hover:text-gray-700 dark:group-hover:text-gray-300">
          {isExpanded ? (
            <MdExpandLess className="text-xl sm:text-2xl transition-transform duration-200" aria-hidden="true" />
          ) : (
            <MdExpandMore className="text-xl sm:text-2xl transition-transform duration-200" aria-hidden="true" />
          )}
        </div>
      </button>

      {/* Email list - collapsible */}
      <div
        className={`transition-all duration-300 ease-in-out overflow-hidden ${
          isExpanded ? 'max-h-[2000px] opacity-100' : 'max-h-0 opacity-0'
        }`}
      >
        <div className="border-t border-gray-200 dark:border-gray-700">
          {emails.map((email, index) => (
            <div
              key={email.id}
              style={{ animationDelay: `${index * 50}ms` }}
              className="animate-fadeIn"
            >
              <EmailItem email={email} />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
