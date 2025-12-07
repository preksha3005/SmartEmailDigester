/**
 * Tests for digest loader utility
 * 
 * Note: These tests are basic validation tests to ensure the utility functions work correctly.
 * Property-based tests are marked as optional in the task list.
 */

import { describe, it, expect } from 'vitest';
import {
  parseDigestFilename,
  isValidDigest,
  parseDigestJSON,
  DigestLoadError,
  isLocalPath,
  validateLocalPath,
} from './digestLoader';
import type { Digest } from '../types';

describe('parseDigestFilename', () => {
  it('should parse valid digest filename', () => {
    const result = parseDigestFilename('digest_20241206_180004.json');
    expect(result).toBeTruthy();
    expect(result).toContain('2024-12-06');
    // Result is ISO string, so time may be in UTC
    const date = new Date(result!);
    expect(date.getFullYear()).toBe(2024);
    expect(date.getMonth()).toBe(11); // December (0-indexed)
    expect(date.getDate()).toBe(6);
  });

  it('should return null for invalid filename format', () => {
    expect(parseDigestFilename('invalid.json')).toBeNull();
    expect(parseDigestFilename('digest_invalid.json')).toBeNull();
    expect(parseDigestFilename('digest_20241206.json')).toBeNull();
  });

  it('should return null for invalid date values', () => {
    expect(parseDigestFilename('digest_20241399_180004.json')).toBeNull();
    expect(parseDigestFilename('digest_20241206_990004.json')).toBeNull();
  });
});

describe('isValidDigest', () => {
  it('should validate correct digest structure', () => {
    const validDigest: Digest = {
      timestamp: '2024-12-06T18:00:04.989063',
      total_emails: 5,
      urgent_count: 1,
      categories: ['Work', 'Personal'],
      emails_by_category: {
        Work: [
          {
            id: '1',
            sender: 'test@example.com',
            sender_name: 'Test User',
            subject: 'Test Subject',
            body: 'Test body',
            date: '2024-12-06T09:15:00',
            category: 'Work',
            summary: 'Test summary',
          },
        ],
      },
      stats: [
        {
          category: 'Work',
          count: 1,
          percentage: 100.0,
        },
      ],
    };

    expect(isValidDigest(validDigest)).toBe(true);
  });

  it('should reject invalid digest structures', () => {
    expect(isValidDigest(null)).toBe(false);
    expect(isValidDigest(undefined)).toBe(false);
    expect(isValidDigest({})).toBe(false);
    expect(isValidDigest({ timestamp: '2024-12-06' })).toBe(false);
    expect(isValidDigest({ timestamp: '2024-12-06', total_emails: 'invalid' })).toBe(false);
  });
});

describe('parseDigestJSON', () => {
  it('should parse valid JSON digest', () => {
    const jsonString = JSON.stringify({
      timestamp: '2024-12-06T18:00:04.989063',
      total_emails: 1,
      urgent_count: 0,
      categories: ['Work'],
      emails_by_category: {
        Work: [
          {
            id: '1',
            sender: 'test@example.com',
            sender_name: 'Test User',
            subject: 'Test',
            body: 'Body',
            date: '2024-12-06T09:15:00',
            category: 'Work',
            summary: 'Summary',
          },
        ],
      },
      stats: [
        {
          category: 'Work',
          count: 1,
          percentage: 100.0,
        },
      ],
    });

    const result = parseDigestJSON(jsonString);
    expect(result).toBeDefined();
    expect(result.total_emails).toBe(1);
    expect(result.categories).toContain('Work');
  });

  it('should throw DigestLoadError for invalid JSON', () => {
    expect(() => parseDigestJSON('invalid json')).toThrow(DigestLoadError);
  });

  it('should throw DigestLoadError for invalid digest structure', () => {
    const invalidDigest = JSON.stringify({ invalid: 'structure' });
    expect(() => parseDigestJSON(invalidDigest)).toThrow(DigestLoadError);
    expect(() => parseDigestJSON(invalidDigest)).toThrow('Invalid digest structure');
  });
});

describe('isLocalPath', () => {
  it('should accept local relative paths', () => {
    expect(isLocalPath('/digest')).toBe(true);
    expect(isLocalPath('./digest')).toBe(true);
    expect(isLocalPath('../digest')).toBe(true);
    expect(isLocalPath('digest')).toBe(true);
  });

  it('should accept file:// protocol', () => {
    expect(isLocalPath('file:///path/to/digest')).toBe(true);
  });

  it('should reject HTTP/HTTPS URLs', () => {
    expect(isLocalPath('http://example.com/digest')).toBe(false);
    expect(isLocalPath('https://example.com/digest')).toBe(false);
    expect(isLocalPath('HTTP://EXAMPLE.COM/digest')).toBe(false);
  });

  it('should reject FTP URLs', () => {
    expect(isLocalPath('ftp://example.com/digest')).toBe(false);
  });

  it('should reject WebSocket URLs', () => {
    expect(isLocalPath('ws://example.com/digest')).toBe(false);
    expect(isLocalPath('wss://example.com/digest')).toBe(false);
  });

  it('should reject protocol-relative URLs', () => {
    expect(isLocalPath('//example.com/digest')).toBe(false);
  });

  it('should reject other remote protocols', () => {
    expect(isLocalPath('data:text/plain,hello')).toBe(false);
    expect(isLocalPath('blob:http://example.com/digest')).toBe(false);
  });
});

describe('validateLocalPath', () => {
  it('should not throw for valid local paths', () => {
    expect(() => validateLocalPath('/digest')).not.toThrow();
    expect(() => validateLocalPath('./digest')).not.toThrow();
    expect(() => validateLocalPath('../digest')).not.toThrow();
  });

  it('should throw DigestLoadError for remote URLs', () => {
    expect(() => validateLocalPath('http://example.com/digest')).toThrow(DigestLoadError);
    expect(() => validateLocalPath('https://example.com/digest')).toThrow(DigestLoadError);
    expect(() => validateLocalPath('https://example.com/digest')).toThrow('Security violation');
  });

  it('should throw DigestLoadError for protocol-relative URLs', () => {
    expect(() => validateLocalPath('//example.com/digest')).toThrow(DigestLoadError);
    expect(() => validateLocalPath('//example.com/digest')).toThrow('remote source');
  });
});
