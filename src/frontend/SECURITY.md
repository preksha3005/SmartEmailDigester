# Frontend Security Features

This document describes the security features implemented in the Inbox Whisperer frontend application.

## Overview

The frontend implements multiple layers of security to protect user data and prevent common web vulnerabilities, particularly XSS (Cross-Site Scripting) attacks.

**Requirement 16.4**: The frontend ensures that all data loading is from local digest files only, and all email content is sanitized before rendering.

## Security Features

### 1. Local Data Loading Validation

**Location**: `src/frontend/src/utils/digestLoader.ts`

All data loading functions validate that paths are local before attempting to load data. This prevents the application from accidentally loading data from remote sources.

**Key Functions**:
- `isLocalPath(url: string)`: Validates that a URL is a local path
- `validateLocalPath(digestDir: string)`: Throws an error if a path is not local

**Protected Against**:
- HTTP/HTTPS URLs
- FTP URLs
- WebSocket URLs (ws://, wss://)
- Protocol-relative URLs (//example.com)
- Data URIs (data:)
- Blob URLs (blob:)

**Allowed Paths**:
- Relative paths (`/digest`, `./digest`, `../digest`)
- File protocol (`file://`)
- Paths without protocol (treated as relative)

**Implementation**:
All digest loading functions (`getMostRecentDigest`, `getAllDigests`, `loadDigestFile`, `readDigestDirectory`) call `validateLocalPath()` before attempting to load data.

### 2. XSS Protection

**Location**: `src/frontend/src/utils/sanitize.ts`

All email content is explicitly sanitized before rendering to prevent XSS attacks. This provides defense-in-depth alongside React's built-in JSX escaping.

**Key Functions**:
- `sanitizeText(text: string)`: Removes control characters and null bytes
- `sanitizeEmail(email: string)`: Validates and sanitizes email addresses
- `sanitizeName(name: string)`: Sanitizes sender names
- `sanitizeSubject(subject: string)`: Sanitizes email subjects
- `sanitizeContent(content: string)`: Sanitizes email body and summary content
- `sanitizeEmail_Object(email)`: Sanitizes all fields of an email object
- `isContentSafe(content: string)`: Validates that content doesn't contain dangerous patterns

**Protected Against**:
- Script tags (`<script>`)
- JavaScript protocol (`javascript:`)
- Event handlers (`onclick=`, `onload=`, etc.)
- HTML tags (removed while preserving content)
- Data URIs with HTML content
- Iframe tags
- Object/Embed tags
- Control characters and null bytes

**Implementation**:
All components that display email content use sanitization functions:
- `EmailItem.tsx`: Sanitizes sender name, sender email, subject, and summary
- `CategoryCard.tsx`: Sanitizes category names
- `StatsSection.tsx`: Sanitizes category names in statistics

### 3. React's Built-in XSS Protection

The application leverages React's automatic escaping of content rendered through JSX. We **never** use `dangerouslySetInnerHTML` anywhere in the application.

**Key Principle**: All content is rendered through JSX expressions (`{variable}`), which React automatically escapes.

## Security Best Practices

### What We Do

✅ Validate all data sources are local before loading
✅ Explicitly sanitize all user-generated content
✅ Use React's JSX for rendering (automatic escaping)
✅ Remove dangerous HTML tags and JavaScript
✅ Validate email addresses and other structured data
✅ Prevent path traversal in filenames

### What We Don't Do

❌ Never use `dangerouslySetInnerHTML`
❌ Never load data from remote URLs
❌ Never execute user-provided JavaScript
❌ Never trust unsanitized input

## Testing

All security features are covered by unit tests:

- **Local Path Validation Tests**: `src/frontend/src/utils/digestLoader.test.ts`
  - Tests for accepting local paths
  - Tests for rejecting remote URLs
  - Tests for rejecting various protocols

- **Sanitization Tests**: `src/frontend/src/utils/sanitize.test.ts`
  - Tests for removing script tags
  - Tests for removing event handlers
  - Tests for removing dangerous protocols
  - Tests for preserving safe content

Run tests with:
```bash
npm test
```

## Security Considerations

### Defense in Depth

We implement multiple layers of security:
1. **Input Validation**: Validate paths before loading
2. **Content Sanitization**: Explicitly clean all content
3. **React Escaping**: Leverage React's automatic escaping
4. **No Dangerous APIs**: Never use dangerous React APIs

### Limitations

While we implement strong XSS protection, users should still:
- Only load digest files from trusted sources
- Keep the application updated
- Report any security concerns

### Future Enhancements

Potential future security improvements:
- Content Security Policy (CSP) headers
- Subresource Integrity (SRI) for dependencies
- Additional input validation for edge cases
- Security audit logging

## Reporting Security Issues

If you discover a security vulnerability, please report it responsibly:
1. Do not open a public issue
2. Contact the maintainers privately
3. Provide detailed information about the vulnerability
4. Allow time for a fix before public disclosure

## References

- [OWASP XSS Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
- [React Security Best Practices](https://react.dev/learn/writing-markup-with-jsx#the-rules-of-jsx)
- [Content Security Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/CSP)
