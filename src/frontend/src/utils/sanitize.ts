/**
 * Content Sanitization Utility
 * 
 * Provides functions to sanitize email content before rendering to prevent XSS attacks.
 * 
 * Security: React's JSX automatically escapes content, but this utility provides
 * additional explicit sanitization for email content that may contain malicious scripts.
 * 
 * Requirement 16.4: Sanitize email content before rendering, use React's built-in XSS protection
 */

/**
 * Sanitize text content by removing potentially dangerous characters and patterns
 * 
 * This function provides defense-in-depth by explicitly cleaning content,
 * even though React's JSX already escapes content by default.
 * 
 * @param text - The text content to sanitize
 * @returns Sanitized text safe for display
 */
export function sanitizeText(text: string): string {
  if (!text || typeof text !== 'string') {
    return '';
  }

  // Remove any null bytes
  let sanitized = text.replace(/\0/g, '');

  // Remove any control characters except newlines, tabs, and carriage returns
  sanitized = sanitized.replace(/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/g, '');

  // Trim excessive whitespace
  sanitized = sanitized.trim();

  return sanitized;
}

/**
 * Sanitize email address to ensure it's safe for display
 * 
 * @param email - The email address to sanitize
 * @returns Sanitized email address
 */
export function sanitizeEmail(email: string): string {
  if (!email || typeof email !== 'string') {
    return '';
  }

  // Basic email validation pattern
  const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  
  // If it doesn't match basic email pattern, return sanitized version
  if (!emailPattern.test(email)) {
    return sanitizeText(email);
  }

  return email.trim();
}

/**
 * Sanitize a name field (sender name, etc.)
 * 
 * @param name - The name to sanitize
 * @returns Sanitized name
 */
export function sanitizeName(name: string): string {
  if (!name || typeof name !== 'string') {
    return '';
  }

  // Remove script tags and their content
  let sanitized = name.replace(/<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>/gi, '');

  // Remove any other HTML-like tags (but keep the content between tags)
  sanitized = sanitized.replace(/<[^>]*>/g, '');

  // Remove script-like patterns
  sanitized = sanitized.replace(/javascript:/gi, '');
  
  // Remove event handlers (e.g., onclick=, onload=)
  sanitized = sanitized.replace(/on\w+\s*=\s*[^"\s]*(?:"[^"]*")?/gi, '');

  return sanitizeText(sanitized);
}

/**
 * Sanitize email subject line
 * 
 * @param subject - The subject line to sanitize
 * @returns Sanitized subject
 */
export function sanitizeSubject(subject: string): string {
  if (!subject || typeof subject !== 'string') {
    return '';
  }

  // Remove script tags and their content
  let sanitized = subject.replace(/<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>/gi, '');

  // Remove any other HTML-like tags (but keep the content between tags)
  sanitized = sanitized.replace(/<[^>]*>/g, '');

  // Remove script-like patterns
  sanitized = sanitized.replace(/javascript:/gi, '');
  
  // Remove event handlers (e.g., onclick=, onload=)
  sanitized = sanitized.replace(/on\w+\s*=\s*[^"\s]*(?:"[^"]*")?/gi, '');

  return sanitizeText(sanitized);
}

/**
 * Sanitize email body or summary content
 * 
 * This is the most important sanitization as body content is most likely
 * to contain malicious content.
 * 
 * @param content - The body or summary content to sanitize
 * @returns Sanitized content
 */
export function sanitizeContent(content: string): string {
  if (!content || typeof content !== 'string') {
    return '';
  }

  // Remove script tags and their content first
  let sanitized = content.replace(/<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>/gi, '');

  // Remove any other HTML tags (but keep the content between tags)
  sanitized = sanitized.replace(/<[^>]*>/g, '');

  // Remove script-like patterns
  sanitized = sanitized.replace(/javascript:/gi, '');
  
  // Remove event handlers (e.g., onclick=, onload=)
  sanitized = sanitized.replace(/on\w+\s*=\s*[^"\s]*(?:"[^"]*")?/gi, '');

  // Remove data URIs that could contain scripts
  sanitized = sanitized.replace(/data:text\/html[^,]*,/gi, '');

  return sanitizeText(sanitized);
}

/**
 * Sanitize an entire email object
 * 
 * Applies appropriate sanitization to each field of an email.
 * 
 * @param email - The email object to sanitize
 * @returns Sanitized email object
 */
export function sanitizeEmail_Object<T extends {
  sender?: string;
  sender_name?: string;
  subject?: string;
  body?: string;
  summary?: string;
  [key: string]: unknown;
}>(email: T): T {
  const sanitized = { ...email };

  if (sanitized.sender) {
    sanitized.sender = sanitizeEmail(sanitized.sender);
  }

  if (sanitized.sender_name) {
    sanitized.sender_name = sanitizeName(sanitized.sender_name);
  }

  if (sanitized.subject) {
    sanitized.subject = sanitizeSubject(sanitized.subject);
  }

  if (sanitized.body) {
    sanitized.body = sanitizeContent(sanitized.body);
  }

  if (sanitized.summary) {
    sanitized.summary = sanitizeContent(sanitized.summary);
  }

  return sanitized;
}

/**
 * Validate that content does not contain dangerous patterns
 * 
 * This is a defensive check that can be used before rendering.
 * Returns true if content appears safe, false if it contains suspicious patterns.
 * 
 * @param content - The content to validate
 * @returns True if content appears safe, false otherwise
 */
export function isContentSafe(content: string): boolean {
  if (!content || typeof content !== 'string') {
    return true;
  }

  // Check for script tags
  if (/<script\b/i.test(content)) {
    return false;
  }

  // Check for javascript: protocol
  if (/javascript:/i.test(content)) {
    return false;
  }

  // Check for event handlers
  if (/on\w+\s*=/i.test(content)) {
    return false;
  }

  // Check for data URIs with HTML
  if (/data:text\/html/i.test(content)) {
    return false;
  }

  // Check for iframe tags
  if (/<iframe\b/i.test(content)) {
    return false;
  }

  // Check for object/embed tags
  if (/<(object|embed)\b/i.test(content)) {
    return false;
  }

  return true;
}
