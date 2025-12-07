/**
 * Central export point for utility functions
 */

export {
  DigestLoadError,
  parseDigestFilename,
  isValidDigest,
  parseDigestJSON,
  readDigestDirectory,
  loadDigestFile,
  getMostRecentDigest,
  getAllDigests,
  isLocalPath,
  validateLocalPath,
} from './digestLoader';

export {
  categoryIconMap,
  getCategoryIcon,
  getCategoryColor,
} from './categoryIcons';

export {
  sanitizeText,
  sanitizeEmail,
  sanitizeName,
  sanitizeSubject,
  sanitizeContent,
  sanitizeEmail_Object,
  isContentSafe,
} from './sanitize';
