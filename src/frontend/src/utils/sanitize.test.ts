/**
 * Tests for content sanitization utilities
 * 
 * These tests verify that email content is properly sanitized to prevent XSS attacks.
 * Requirement 16.4: Sanitize email content before rendering
 */

import { describe, it, expect } from 'vitest';
import {
  sanitizeText,
  sanitizeEmail,
  sanitizeName,
  sanitizeSubject,
  sanitizeContent,
  sanitizeEmail_Object,
  isContentSafe,
} from './sanitize';

describe('sanitizeText', () => {
  it('should return empty string for null or undefined', () => {
    expect(sanitizeText(null as any)).toBe('');
    expect(sanitizeText(undefined as any)).toBe('');
  });

  it('should remove null bytes', () => {
    expect(sanitizeText('hello\0world')).toBe('helloworld');
  });

  it('should remove control characters', () => {
    expect(sanitizeText('hello\x01\x02world')).toBe('helloworld');
  });

  it('should preserve newlines and tabs', () => {
    expect(sanitizeText('hello\nworld\ttab')).toContain('\n');
    expect(sanitizeText('hello\nworld\ttab')).toContain('\t');
  });

  it('should trim whitespace', () => {
    expect(sanitizeText('  hello world  ')).toBe('hello world');
  });
});

describe('sanitizeEmail', () => {
  it('should return valid email addresses unchanged', () => {
    expect(sanitizeEmail('user@example.com')).toBe('user@example.com');
    expect(sanitizeEmail('test.user+tag@example.co.uk')).toBe('test.user+tag@example.co.uk');
  });

  it('should sanitize invalid email addresses', () => {
    expect(sanitizeEmail('not-an-email')).toBe('not-an-email');
    expect(sanitizeEmail('')).toBe('');
  });

  it('should trim whitespace from emails', () => {
    expect(sanitizeEmail('  user@example.com  ')).toBe('user@example.com');
  });
});

describe('sanitizeName', () => {
  it('should remove HTML tags', () => {
    expect(sanitizeName('John <script>alert("xss")</script> Doe')).toBe('John  Doe');
    expect(sanitizeName('Jane <b>Bold</b> Smith')).toBe('Jane Bold Smith');
  });

  it('should remove javascript: protocol', () => {
    expect(sanitizeName('javascript:alert("xss")')).toBe('alert("xss")');
  });

  it('should remove event handlers', () => {
    const result1 = sanitizeName('John onclick=alert("xss") Doe');
    expect(result1).not.toContain('onclick');
    expect(result1).not.toContain('alert');
    expect(result1).toContain('John');
    expect(result1).toContain('Doe');
    
    const result2 = sanitizeName('Jane onload=malicious() Smith');
    expect(result2).not.toContain('onload');
    expect(result2).not.toContain('malicious');
    expect(result2).toContain('Jane');
    expect(result2).toContain('Smith');
  });

  it('should preserve normal names', () => {
    expect(sanitizeName('John Doe')).toBe('John Doe');
    expect(sanitizeName("O'Brien")).toBe("O'Brien");
  });
});

describe('sanitizeSubject', () => {
  it('should remove HTML tags', () => {
    expect(sanitizeSubject('Meeting <script>alert("xss")</script> Tomorrow')).toBe('Meeting  Tomorrow');
    expect(sanitizeSubject('Important <b>Update</b>')).toBe('Important Update');
  });

  it('should remove javascript: protocol', () => {
    expect(sanitizeSubject('javascript:alert("xss")')).toBe('alert("xss")');
  });

  it('should remove event handlers', () => {
    const result = sanitizeSubject('Subject onclick=alert("xss")');
    expect(result).not.toContain('onclick');
    expect(result).not.toContain('alert');
    expect(result).toContain('Subject');
  });

  it('should preserve normal subjects', () => {
    expect(sanitizeSubject('Meeting Tomorrow at 3pm')).toBe('Meeting Tomorrow at 3pm');
    expect(sanitizeSubject('Re: Your Question')).toBe('Re: Your Question');
  });
});

describe('sanitizeContent', () => {
  it('should remove HTML tags', () => {
    expect(sanitizeContent('Hello <b>world</b>')).toBe('Hello world');
    expect(sanitizeContent('<p>Paragraph</p>')).toBe('Paragraph');
  });

  it('should remove script tags and content', () => {
    expect(sanitizeContent('Hello <script>alert("xss")</script> world')).toBe('Hello  world');
  });

  it('should remove javascript: protocol', () => {
    expect(sanitizeContent('Click javascript:alert("xss") here')).toBe('Click alert("xss") here');
  });

  it('should remove event handlers', () => {
    const result = sanitizeContent('Text onclick=alert("xss")');
    expect(result).not.toContain('onclick');
    expect(result).not.toContain('alert');
    expect(result).toContain('Text');
  });

  it('should remove data URIs with HTML', () => {
    const result = sanitizeContent('data:text/html,<script>alert("xss")</script>');
    expect(result).not.toContain('data:text/html');
    expect(result).not.toContain('<script>');
    // The dangerous parts should be removed
  });

  it('should preserve normal content', () => {
    const normalContent = 'This is a normal email message with some text.';
    expect(sanitizeContent(normalContent)).toBe(normalContent);
  });
});

describe('sanitizeEmail_Object', () => {
  it('should sanitize all email fields', () => {
    const email = {
      sender: '  user@example.com  ',
      sender_name: 'John <script>alert("xss")</script> Doe',
      subject: 'Meeting <b>Tomorrow</b>',
      body: 'Hello <script>alert("xss")</script> world',
      summary: 'Meeting summary <b>text</b>',
    };

    const sanitized = sanitizeEmail_Object(email);

    expect(sanitized.sender).toBe('user@example.com');
    expect(sanitized.sender_name).toBe('John  Doe');
    expect(sanitized.subject).toBe('Meeting Tomorrow');
    expect(sanitized.body).toBe('Hello  world');
    expect(sanitized.summary).toBe('Meeting summary text');
  });

  it('should preserve other fields unchanged', () => {
    const email = {
      sender: 'user@example.com',
      sender_name: 'John Doe',
      subject: 'Test',
      body: 'Body',
      summary: 'Summary',
      id: '123',
      date: '2024-12-06',
      category: 'Work',
    };

    const sanitized = sanitizeEmail_Object(email);

    expect(sanitized.id).toBe('123');
    expect(sanitized.date).toBe('2024-12-06');
    expect(sanitized.category).toBe('Work');
  });
});

describe('isContentSafe', () => {
  it('should return true for safe content', () => {
    expect(isContentSafe('Normal text content')).toBe(true);
    expect(isContentSafe('Email with numbers 123 and symbols !@#')).toBe(true);
  });

  it('should return false for script tags', () => {
    expect(isContentSafe('<script>alert("xss")</script>')).toBe(false);
    expect(isContentSafe('Text <SCRIPT>alert("xss")</SCRIPT> more')).toBe(false);
  });

  it('should return false for javascript: protocol', () => {
    expect(isContentSafe('javascript:alert("xss")')).toBe(false);
    expect(isContentSafe('JAVASCRIPT:alert("xss")')).toBe(false);
  });

  it('should return false for event handlers', () => {
    expect(isContentSafe('onclick=alert("xss")')).toBe(false);
    expect(isContentSafe('onload=malicious()')).toBe(false);
    expect(isContentSafe('ONCLICK=alert("xss")')).toBe(false);
  });

  it('should return false for data URIs with HTML', () => {
    expect(isContentSafe('data:text/html,<script>alert("xss")</script>')).toBe(false);
  });

  it('should return false for iframe tags', () => {
    expect(isContentSafe('<iframe src="malicious.com"></iframe>')).toBe(false);
  });

  it('should return false for object/embed tags', () => {
    expect(isContentSafe('<object data="malicious.swf"></object>')).toBe(false);
    expect(isContentSafe('<embed src="malicious.swf">')).toBe(false);
  });

  it('should return true for empty or null content', () => {
    expect(isContentSafe('')).toBe(true);
    expect(isContentSafe(null as any)).toBe(true);
    expect(isContentSafe(undefined as any)).toBe(true);
  });
});
