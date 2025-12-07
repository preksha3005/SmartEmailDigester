/**
 * Digest Loader Utility
 * 
 * Provides functions to read and parse digest files from the digest directory.
 * Handles file reading errors gracefully and provides utilities to get the most recent digest.
 * 
 * Security: All data loading is restricted to local digest files only.
 * Remote data fetching is prevented to ensure privacy and security.
 * 
 * Requirements: 9.1, 13.1, 16.4
 */

import type { Digest, DigestMetadata } from '../types';

/**
 * Error class for digest loading operations
 */
export class DigestLoadError extends Error {
  public readonly cause?: unknown;
  
  constructor(message: string, cause?: unknown) {
    super(message);
    this.name = 'DigestLoadError';
    this.cause = cause;
  }
}

/**
 * Validate that a URL is a local path and not a remote URL
 * Prevents loading data from remote sources for security
 * 
 * Requirement 16.4: Verify all data loads are from local digest files
 * 
 * @param url - The URL to validate
 * @returns True if the URL is local, false if it's remote
 */
export function isLocalPath(url: string): boolean {
  try {
    // Check for absolute URLs with protocols
    if (url.match(/^[a-zA-Z][a-zA-Z0-9+.-]*:\/\//)) {
      // Allow only file:// protocol and relative paths starting with /
      return url.startsWith('file://');
    }
    
    // Check for protocol-relative URLs (//example.com)
    if (url.startsWith('//')) {
      return false;
    }
    
    // Check for common remote URL patterns and data URIs
    if (url.match(/^(https?|ftp|ws|wss|data|blob):/i)) {
      return false;
    }
    
    // Allow relative paths (starting with / or ./ or ../)
    if (url.startsWith('/') || url.startsWith('./') || url.startsWith('../')) {
      return true;
    }
    
    // Allow paths without protocol (treated as relative)
    return true;
  } catch {
    // If parsing fails, reject for safety
    return false;
  }
}

/**
 * Validate that a digest directory path is local
 * Throws an error if the path appears to be remote
 * 
 * Requirement 16.4: Prevent remote data fetching
 * 
 * @param digestDir - The digest directory path to validate
 * @throws DigestLoadError if the path is not local
 */
export function validateLocalPath(digestDir: string): void {
  if (!isLocalPath(digestDir)) {
    throw new DigestLoadError(
      `Security violation: Attempted to load data from remote source: ${digestDir}. ` +
      'Only local digest files are allowed for privacy and security.'
    );
  }
}

/**
 * Parse a digest filename to extract timestamp
 * Expected format: digest_YYYYMMDD_HHMMSS.json
 * 
 * @param filename - The digest filename
 * @returns Parsed timestamp as ISO string or null if invalid format
 */
export function parseDigestFilename(filename: string): string | null {
  const match = filename.match(/digest_(\d{8})_(\d{6})\.json$/);
  if (!match) {
    return null;
  }

  const [, dateStr, timeStr] = match;
  const year = dateStr.substring(0, 4);
  const month = dateStr.substring(4, 6);
  const day = dateStr.substring(6, 8);
  const hour = timeStr.substring(0, 2);
  const minute = timeStr.substring(2, 4);
  const second = timeStr.substring(4, 6);

  try {
    const timestamp = `${year}-${month}-${day}T${hour}:${minute}:${second}`;
    // Validate by creating a Date object
    const date = new Date(timestamp);
    if (isNaN(date.getTime())) {
      return null;
    }
    return date.toISOString();
  } catch {
    return null;
  }
}

/**
 * Validate that a parsed object matches the Digest interface structure
 * 
 * @param data - The parsed JSON data
 * @returns True if valid, false otherwise
 */
export function isValidDigest(data: unknown): data is Digest {
  if (!data || typeof data !== 'object') {
    return false;
  }

  const digest = data as Record<string, unknown>;

  return (
    typeof digest.timestamp === 'string' &&
    typeof digest.total_emails === 'number' &&
    typeof digest.urgent_count === 'number' &&
    Array.isArray(digest.categories) &&
    digest.categories.every((cat) => typeof cat === 'string') &&
    typeof digest.emails_by_category === 'object' &&
    digest.emails_by_category !== null &&
    Array.isArray(digest.stats) &&
    digest.stats.every(
      (stat: unknown) =>
        stat &&
        typeof stat === 'object' &&
        'category' in stat &&
        'count' in stat &&
        'percentage' in stat
    )
  );
}

/**
 * Parse a JSON digest file content
 * 
 * @param content - The raw JSON string content
 * @returns Parsed Digest object
 * @throws DigestLoadError if parsing fails or data is invalid
 */
export function parseDigestJSON(content: string): Digest {
  try {
    const data = JSON.parse(content);
    
    if (!isValidDigest(data)) {
      throw new DigestLoadError('Invalid digest structure: missing required fields');
    }

    return data;
  } catch (error) {
    if (error instanceof DigestLoadError) {
      throw error;
    }
    throw new DigestLoadError(
      'Failed to parse digest JSON',
      error
    );
  }
}

/**
 * Read digest directory and return list of digest files
 * 
 * Note: In a browser environment, this function expects the digest files
 * to be accessible via HTTP requests. The actual implementation will depend
 * on how the frontend is served and how it accesses the digest directory.
 * 
 * Security: Validates that the digest directory is a local path before loading.
 * 
 * @param digestDir - Path to the digest directory (default: '/digest')
 * @returns Promise resolving to array of DigestMetadata
 * @throws DigestLoadError if directory cannot be read or path is not local
 */
export async function readDigestDirectory(
  digestDir: string = '/digest'
): Promise<DigestMetadata[]> {
  // Requirement 16.4: Validate that we're only loading from local paths
  validateLocalPath(digestDir);
  
  try {
    // In a browser environment, we need to fetch a directory listing
    // This assumes the server provides a way to list files (e.g., via an API endpoint)
    // For now, we'll implement a fallback that tries to read known digest files
    
    // Attempt to fetch a directory listing endpoint
    const response = await fetch(`${digestDir}/index.json`);
    
    if (response.ok) {
      const files = await response.json() as string[];
      const metadataList: DigestMetadata[] = [];

      for (const filename of files) {
        if (!filename.endsWith('.json') || filename === 'index.json') {
          continue;
        }

        const timestamp = parseDigestFilename(filename);
        if (!timestamp) {
          continue;
        }

        try {
          const digestContent = await fetch(`${digestDir}/${filename}`);
          const digest = parseDigestJSON(await digestContent.text());
          
          metadataList.push({
            id: filename.replace('.json', ''),
            filename,
            timestamp: digest.timestamp,
            email_count: digest.total_emails,
          });
        } catch (error) {
          // Skip files that can't be parsed
          console.warn(`Failed to load digest ${filename}:`, error);
        }
      }

      return metadataList;
    }

    // Fallback: If no index.json exists, return empty array
    // The application can still work by loading specific digest files
    return [];
  } catch (error) {
    throw new DigestLoadError(
      'Failed to read digest directory',
      error
    );
  }
}

/**
 * Load a specific digest file by filename
 * 
 * Security: Validates that the digest directory is a local path before loading.
 * 
 * @param filename - The digest filename (e.g., 'digest_20241206_180004.json')
 * @param digestDir - Path to the digest directory (default: '/digest')
 * @returns Promise resolving to Digest object
 * @throws DigestLoadError if file cannot be read, parsed, or path is not local
 */
export async function loadDigestFile(
  filename: string,
  digestDir: string = '/digest'
): Promise<Digest> {
  // Requirement 16.4: Validate that we're only loading from local paths
  validateLocalPath(digestDir);
  
  // Additional validation: ensure filename doesn't contain path traversal attempts
  if (filename.includes('..') || filename.includes('/') || filename.includes('\\')) {
    throw new DigestLoadError(
      'Security violation: Invalid filename. Path traversal attempts are not allowed.'
    );
  }
  
  try {
    const response = await fetch(`${digestDir}/${filename}`);
    
    if (!response.ok) {
      throw new DigestLoadError(
        `Failed to fetch digest file: ${response.status} ${response.statusText}`
      );
    }

    const content = await response.text();
    return parseDigestJSON(content);
  } catch (error) {
    if (error instanceof DigestLoadError) {
      throw error;
    }
    throw new DigestLoadError(
      `Failed to load digest file: ${filename}`,
      error
    );
  }
}

/**
 * Get the most recent digest from the digest directory
 * 
 * Security: Validates that the digest directory is a local path before loading.
 * 
 * @param digestDir - Path to the digest directory (default: '/digest')
 * @returns Promise resolving to the most recent Digest object, or null if no digests exist
 * @throws DigestLoadError if reading fails or path is not local
 */
export async function getMostRecentDigest(
  digestDir: string = '/digest'
): Promise<Digest | null> {
  // Requirement 16.4: Validate that we're only loading from local paths
  validateLocalPath(digestDir);
  
  try {
    const digests = await readDigestDirectory(digestDir);
    
    if (digests.length === 0) {
      return null;
    }

    // Sort by timestamp descending (most recent first)
    digests.sort((a, b) => {
      const dateA = new Date(a.timestamp).getTime();
      const dateB = new Date(b.timestamp).getTime();
      return dateB - dateA;
    });

    const mostRecent = digests[0];
    return await loadDigestFile(mostRecent.filename, digestDir);
  } catch (error) {
    if (error instanceof DigestLoadError) {
      throw error;
    }
    throw new DigestLoadError(
      'Failed to get most recent digest',
      error
    );
  }
}

/**
 * Get all available digests sorted by timestamp (most recent first)
 * 
 * Security: Validates that the digest directory is a local path before loading.
 * 
 * @param digestDir - Path to the digest directory (default: '/digest')
 * @returns Promise resolving to array of DigestMetadata sorted by timestamp
 * @throws DigestLoadError if reading fails or path is not local
 */
export async function getAllDigests(
  digestDir: string = '/digest'
): Promise<DigestMetadata[]> {
  // Requirement 16.4: Validate that we're only loading from local paths
  validateLocalPath(digestDir);
  
  try {
    const digests = await readDigestDirectory(digestDir);
    
    // Sort by timestamp descending (most recent first)
    digests.sort((a, b) => {
      const dateA = new Date(a.timestamp).getTime();
      const dateB = new Date(b.timestamp).getTime();
      return dateB - dateA;
    });

    return digests;
  } catch (error) {
    if (error instanceof DigestLoadError) {
      throw error;
    }
    throw new DigestLoadError(
      'Failed to get all digests',
      error
    );
  }
}
