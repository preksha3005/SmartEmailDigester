/**
 * Type definitions for Inbox Whisperer frontend
 * Based on the design document data models
 */

/**
 * Represents a processed email with classification and summary
 */
export interface ProcessedEmail {
  id: string;
  sender: string;
  sender_name: string;
  subject: string;
  body: string;
  date: string;
  category: string;
  summary: string;
}

/**
 * Statistics for a single email category
 */
export interface CategoryStats {
  category: string;
  count: number;
  percentage: number;
}

/**
 * Complete email digest containing all processed emails and metadata
 */
export interface Digest {
  timestamp: string;
  total_emails: number;
  urgent_count: number;
  categories: string[];
  emails_by_category: Record<string, ProcessedEmail[]>;
  stats: CategoryStats[];
}

/**
 * Metadata for a digest file (used for listing past digests)
 */
export interface DigestMetadata {
  id: string;
  filename: string;
  timestamp: string;
  email_count: number;
}

/**
 * Theme type for light/dark mode
 */
export type Theme = 'dark' | 'light';

/**
 * Valid email categories as defined in the requirements
 */
export type EmailCategory = 
  | 'Work'
  | 'Personal'
  | 'Newsletters'
  | 'Promotions'
  | 'Urgent'
  | 'Low Priority'
  | 'Uncategorized';

/**
 * Backend execution status
 */
export type ExecutionStatus = 'idle' | 'running' | 'success' | 'error';

/**
 * Backend execution result
 */
export interface ExecutionResult {
  status: ExecutionStatus;
  stdout?: string;
  stderr?: string;
  digestPath?: string;
}
