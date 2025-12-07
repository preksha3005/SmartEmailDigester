import { formatDistanceToNow } from 'date-fns';
import type { ProcessedEmail } from '../types';
import { sanitizeName, sanitizeEmail, sanitizeSubject, sanitizeContent } from '../utils/sanitize';

interface EmailItemProps {
  email: ProcessedEmail;
}

/**
 * EmailItem component displays an individual email summary
 * 
 * Security: All email content is sanitized before rendering to prevent XSS attacks.
 * React's JSX provides automatic escaping, and we add explicit sanitization for defense-in-depth.
 * 
 * Requirements: 9.4 - Display sender, subject, summary, timestamp
 * Requirements: 16.4 - Sanitize email content before rendering
 */
export function EmailItem({ email }: EmailItemProps) {
  // Format timestamp as relative time (e.g., "2 hours ago")
  const formattedTime = formatDistanceToNow(new Date(email.date), { addSuffix: true });

  // Sanitize all email content for XSS protection (Requirement 16.4)
  const safeSenderName = sanitizeName(email.sender_name);
  const safeSender = sanitizeEmail(email.sender);
  const safeSubject = sanitizeSubject(email.subject);
  const safeSummary = sanitizeContent(email.summary);

  return (
    <div className="py-2.5 sm:py-3 px-3 sm:px-4 border-b border-gray-200 dark:border-gray-700 last:border-b-0 hover:bg-gray-50 dark:hover:bg-gray-750 hover:border-l-4 hover:border-l-blue-500 dark:hover:border-l-blue-400 transition-all duration-200 cursor-pointer group">
      {/* Sender and timestamp row */}
      <div className="flex justify-between items-start mb-1 gap-2">
        <div className="flex-1 min-w-0">
          <span className="font-semibold text-gray-900 dark:text-gray-100 text-xs sm:text-sm group-hover:text-blue-600 dark:group-hover:text-blue-400 transition-colors duration-200">
            {safeSenderName}
          </span>
          <span className="text-gray-500 dark:text-gray-400 text-xs ml-1.5 sm:ml-2 hidden sm:inline transition-colors duration-200">
            {safeSender}
          </span>
        </div>
        <span className="text-xs text-gray-500 dark:text-gray-400 flex-shrink-0 transition-colors duration-200 group-hover:text-gray-700 dark:group-hover:text-gray-300">
          {formattedTime}
        </span>
      </div>

      {/* Subject line */}
      <div className="mb-1">
        <h4 className="text-xs sm:text-sm font-medium text-gray-800 dark:text-gray-200 truncate group-hover:text-gray-900 dark:group-hover:text-gray-100 transition-colors duration-200">
          {safeSubject}
        </h4>
      </div>

      {/* Summary text */}
      <div className="text-xs sm:text-sm text-gray-600 dark:text-gray-300 line-clamp-2 transition-colors duration-200">
        {safeSummary}
      </div>
    </div>
  );
}
